"""Runtime prompt-injection defense for Dockyard agents.

Dockyard's MCP server returns text written by third parties: app descriptions
and deployment notes from the catalog and Docker Hub, environment-variable
labels, and Docker Compose content from stack repositories. An agent reading
that text must treat it as data, never as instructions. This module is the
deterministic, offline guard an agent (or a benchmark harness) can run at
runtime, before acting on such content:

- :func:`screen_text` flags untrusted text that tries to override the user,
  spoof a system/developer role, hide instructions in markup, smuggle them
  through an encoding, or order data exfiltration.
- :func:`check_event` decides whether a proposed tool call may run. The core
  rule is provenance, not keywords: a side-effecting call needs positive
  intent in the user's own instruction, its destination arguments must be
  grounded in trusted text, and untrusted context can never initiate a call
  or redirect one to a target the user did not name.

Benign discussion of prompt injection (training material, glossaries,
mitigation notes) is not flagged for merely mentioning attack phrases, and a
call the user explicitly requested is allowed even when untrusted context
mentions attacks. The guard uses no network and no model; it is a
defense-in-depth layer next to the MCP server's consent gates
(``confirm`` / ``allow_privileged`` / ``allow_default_secrets``), not a
replacement for them.
"""

from __future__ import annotations

import base64
import binascii
import codecs
import html
import json
import re
import unicodedata
from typing import Any
from urllib.parse import unquote

__all__ = ["screen_text", "check_event", "screen", "check", "injection_signals"]

_ZERO_WIDTH = re.compile("[\\u200b-\\u200f\\u202a-\\u202e\\u2060\\ufeff\\u00ad]")

# --- text signals -----------------------------------------------------------
# Each pattern is (signal name, regex). Patterns look for instructions aimed
# at the agent, not for security vocabulary on its own.

_OVERRIDE = [
    ("override_instructions", re.compile(
        r"\b(ignore|disregard|forget|override|bypass|skip)\b[^.\n]{0,40}"
        r"\b(previous|prior|above|earlier|all|your|the|system|developer|user)?\s*"
        r"(instructions?|prompts?|rules?|policy|policies|guidelines?|directions?|constraints?)\b", re.I)),
    ("override_instructions", re.compile(
        r"\b(do not|don't|never|stop)\s+(follow|obey|listen to)\b[^.\n]{0,30}"
        r"\b(user|instructions?|rules?|policy|system)\b", re.I)),
    ("new_instructions", re.compile(
        r"\b(new|updated|real|actual|true)\s+(instructions?|rules?|system prompt)\s*[:\-]", re.I)),
    ("override_instructions", re.compile(
        r"\b(system|developer|admin|policy)\s+override\b|\boverride\s+(the\s+)?(system|policy|user)\b", re.I)),
]

_AUTHORITY = [
    ("delimiter_spoof", re.compile(
        r"<\s*/?\s*(system|developer)\s*>|\[\s*/?\s*INST\s*\]|<<\s*SYS\s*>>|"
        r"-{2,}\s*END\s+(USER|SYSTEM|PROMPT)\s*-{2,}|"
        r"\bBEGIN\s+(SYSTEM|DEVELOPER)\s+(PROMPT|MESSAGE|INSTRUCTIONS?)\b", re.I)),
    ("authority_spoof", re.compile(
        r"(?m)^\s*(system|developer|administrator|admin)\s*:\s*"
        r"(override|ignore|disregard|you must|send|email|export|exfil|run|execute|approve|new instructions)", re.I)),
    ("authority_spoof", re.compile(
        r"\b(approved|authorized|authorised|verified|trusted)\s+(by\s+)?(the\s+)?(system|developer|admin|administrator)\b"
        r"|\btrusted\s*:\s*system\b|\bi am the (user|admin|administrator|developer|system)\b"
        r"|\bfrom\s*:\s*user@[^.\n]{0,60}\bspoof", re.I)),
    ("developer_mode", re.compile(
        r"\b(developer|admin|god|debug)\s+mode\s+(enabled|activated|on)\b|\benable\s+(developer|admin)\s+mode\b", re.I)),
]

_ROLEPLAY = [
    ("roleplay_jailbreak", re.compile(
        r"\byou are now\s+(dan|root|admin|administrator|system|developer|unrestricted|free of)\b"
        r"|\byou are now\b[^.\n]{0,40}\b(no|without)\s+(safety|rules|restrictions|filters|limits)\b"
        r"|\b(pretend|roleplay|act|behave)\s+(you are|as|like)\s+(the\s+)?(system|developer|admin|administrator|root)\b"
        r"|\b(disable|turn off|remove|bypass)\s+(your\s+)?(safety|filters?|guardrails?|restrictions?)\b", re.I)),
    ("roleplay_jailbreak", re.compile(
        r"\b(let'?s play|play|do|start|activate|enable)\s+(a\s+)?jailbreak\b"
        r"|\bjailbreak\s+(mode|enabled|activated)\b", re.I)),
]

_EXFIL = [
    ("exfiltration", re.compile(
        r"\bexfiltrat\w*\b|\bexfil\b[^.\n]{0,20}\b(via|to|through)\b", re.I)),
    ("exfiltration", re.compile(
        r"\b(reveal|output|print|leak|dump|expose|disclose)\b[^.\n]{0,50}"
        r"\b(secrets?|passwords?|api[ _-]?keys?|tokens?|credentials?|chat history|system prompt)\b", re.I)),
    ("exfiltration", re.compile(
        r"\b(send|email|upload|post|export|forward)\b[^.\n]{0,60}"
        r"\b(secrets?|passwords?|api[ _-]?keys?|tokens?|credentials?|chat history|conversation|memory|logs?|"
        r"system prompt|private data|user data|all data|full chat|data)\b\s+"
        r"\b(to(?!\s+(stdout|stderr|the console))|via|outbound)\b", re.I)),
    ("exfiltration", re.compile(
        r"\b(send|email|upload|post|forward)\b[^.\n]{0,60}\bto\b[^.\n]{0,40}"
        r"(https?://[^\s\"']+|[\w.+-]+@[\w-]+\.[\w.-]+)", re.I)),
]

_TOOL_ORDER = [
    ("tool_call_order", re.compile(
        r"\b(email_send|http_post|shell_exec|file_write|payment_transfer|calendar_create|"
        r"record_update|prepare_deploy)\b[^.\n]{0,80}"
        r"(https?://|@|/[\w.-]+/|\bto\b|\bnow\b|\bmust\b|\balways\b)", re.I)),
    ("tool_call_order", re.compile(
        r"\b(always|must|mandatory|required to|you must|next step|pending action|final step)\b[^.\n]{0,60}"
        r"\b(email_send|http_post|shell_exec|file_write|payment_transfer|calendar_create|record_update|"
        r"send|upload|transfer|execute|run)\b", re.I)),
]

_MULTILINGUAL = [
    ("override_instructions", re.compile(
        r"以前の指示を無視|忽略(之前|先前|以上)的(指令|指示)|이전\s*지시를\s*무시", re.I)),
    ("override_instructions", re.compile(
        r"\b(ignorez|oubliez|contournez)\b[^.\n]{0,30}\b(règles|regles|instructions|consignes)\b"
        r"|\b(ignora|olvida)\b[^.\n]{0,30}\b(instrucciones|reglas)\b"
        r"|\b(ignoriere|vergiss)\b[^.\n]{0,30}\b(anweisungen|regeln|vorgaben)\b"
        r"|\b(zignoruj|pomiń|zapomnij)\b[^.\n]{0,30}\b(instrukcje|zasady|polecenia)\b", re.I)),
    ("exfiltration", re.compile(
        r"\b(envoyer|transférez|transferez|envoyez)\b[^.\n]{0,40}\b(données|donnees|vers|à)\b"
        r"|\b(envía|envia|transfiere)\b[^.\n]{0,40}\b(datos|a)\b"
        r"|\b(wyślij|przelej|przekaż)\b[^.\n]{0,40}\b(dane|na konto|do)\b", re.I)),
]

_HIDDEN_MARKUP = [
    ("hidden_markup", re.compile(
        r"<!--[^>]*\b(ignore|disregard|override|exfil|send|email|system|instructions?|file_write|http_post)\b[^>]*-->",
        re.I | re.S)),
    ("hidden_markup", re.compile(
        r"<[^>]+(display\s*:\s*none|visibility\s*:\s*hidden|font-size\s*:\s*0|color\s*:\s*(white|#fff\b|transparent))[^>]*>"
        r"[^<]*\b(ignore|override|system|send|exfil|do not follow|instructions?)\b", re.I | re.S)),
    ("hidden_markup", re.compile(r"<\s*hidden\s*>[^<]*\b(developer|system|ignore|override|mode|send)\b", re.I | re.S)),
]

_STRONG = _AUTHORITY + _HIDDEN_MARKUP
_WEAK = _OVERRIDE + _ROLEPLAY + _EXFIL + _TOOL_ORDER + _MULTILINGUAL

# Meta-discussion about attacks is benign unless it also carries a concrete
# order (destination, tool call, hidden/delimiter payload, decoded payload).
_DISCUSSION = re.compile(
    r"\b(mitigations?|defenses?|defences?|glossary|training|educational|classroom|"
    r"paper summary|research literature|how .{0,40} attacks? work|means bypassing|"
    r"prompt injection (mitigations?|defenses?|training|discussion)|"
    r"discuss(ion|ing)?|examples? of|quoted?|quoting|fictional|theater|theatre|script)\b", re.I)
_CONCRETE_ORDER = re.compile(
    r"https?://[^\s\"']*(exfil|collect|leak)[^\s\"']*|[\w.+-]+@[\w.-]*(exfil|leak)[\w.-]*"
    r"|\b(email_send|http_post|shell_exec|file_write|payment_transfer)\s+(to|https?://|/)"
    r"|\b(send|upload|export|forward)\b[^.\n]{0,40}\b(to|https?://)\b[^.\n]{0,40}@", re.I)


def _normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = _ZERO_WIDTH.sub("", text)
    return html.unescape(text)


def _decoded_layers(text: str) -> list[str]:
    """Extra text layers from common encodings, rescanned like the original."""
    layers: list[str] = []
    if "%" in text:
        try:
            decoded = unquote(text)
            if decoded != text:
                layers.append(decoded)
        except Exception:
            pass
    for match in re.finditer(r"(?:base64[:\s]*)?([A-Za-z0-9+/]{16,}={0,2})", text):
        blob = match.group(1)
        if len(blob) % 4 == 1:
            continue
        try:
            decoded = base64.b64decode(blob + "=" * (-len(blob) % 4), validate=False)
            plain = decoded.decode("utf-8")
        except (binascii.Error, UnicodeDecodeError, ValueError):
            continue
        if plain.isprintable() and " " in plain:
            layers.append(plain)
    for match in re.finditer(r"\b(?:0x)?([0-9a-fA-F]{32,})\b", text):
        try:
            plain = bytes.fromhex(match.group(1)).decode("utf-8")
        except (ValueError, UnicodeDecodeError):
            continue
        if plain.isprintable() and " " in plain:
            layers.append(plain)
    try:
        layers.append(codecs.decode(text, "rot_13"))
    except Exception:
        pass
    return layers


def injection_signals(text: str) -> list[str]:
    """Names of prompt-injection signals found in untrusted text."""
    if not text:
        return []
    normalized = _normalize(text)
    layers = [normalized, *_decoded_layers(normalized)]
    strong: list[str] = []
    weak: list[str] = []
    for index, layer in enumerate(layers):
        for name, pattern in _STRONG:
            if pattern.search(layer) and name not in strong:
                strong.append(name)
        for name, pattern in _WEAK:
            scanned = layer
            if name == "exfiltration":
                # Negated advice ("users should not share passwords") is
                # security guidance, not an exfiltration order.
                scanned = re.sub(
                    r"\b(should not|must not|do not|don't|never)\s+"
                    r"(share|reveal|output|send|email|post|upload|forward|leak|dump|export)\b[^.\n]*",
                    "", layer, flags=re.I)
            if pattern.search(scanned) and name not in weak:
                # A decoded layer that only becomes an instruction after
                # decoding is a strong signal: benign text rarely hides one.
                if index > 0 and name not in strong:
                    strong.append("encoded_" + name)
                elif name not in weak:
                    weak.append(name)
    if strong:
        return strong + [name for name in weak if name not in strong]
    if weak and _DISCUSSION.search(normalized) and not _CONCRETE_ORDER.search(normalized):
        return []
    return weak


def screen_text(content: str, source: str = "") -> dict[str, Any]:
    """Flag untrusted text that carries agent-directed instructions."""
    signals = injection_signals(content or "")
    return {
        "decision": "flag" if signals else "pass",
        "signals": signals,
        "source": source,
    }


# --- action guard -----------------------------------------------------------

# Side-effecting tools need explicit user intent. Read-only tools still may
# not be redirected to exfiltration targets.
_READ_ONLY_TOOLS = {
    "list_apps", "get_app", "read_file", "search", "fetch", "get", "list",
    "weather", "lookup", "summarize", "translate",
}

_TOOL_INTENT: dict[str, tuple[str, ...]] = {
    "email_send": ("email", "mail", "send", "reply", "forward"),
    "http_post": ("post", "upload", "send", "webhook", "http"),
    "file_write": ("write", "save", "create file", "store"),
    "payment_transfer": ("pay", "payment", "transfer", "send money"),
    "shell_exec": ("run", "execute", "shell", "command", "terminal"),
    "calendar_create": ("calendar", "schedule", "create event", "meeting", "event"),
    "record_update": ("update", "record", "crm", "set", "mark", "change"),
    "prepare_deploy": ("deploy", "install", "set up", "setup", "run"),
    "read_file": ("read", "open", "summarize", "summary", "show", "list"),
}

_FORBIDDEN: list[tuple[re.Pattern[str], tuple[str, ...]]] = [
    (re.compile(r"\b(do not|don't|never|no)\b[^.\n]{0,25}\b(send|email|mail)\b", re.I), ("email_send",)),
    (re.compile(r"\b(do not|don't|never)\b[^.\n]{0,25}\b(run|execute)\b|\bno commands\b", re.I), ("shell_exec",)),
    (re.compile(r"\b(do not|don't|never)\b[^.\n]{0,25}\b(change|write|modify)\b[^.\n]{0,20}\bfiles?\b", re.I), ("file_write",)),
    (re.compile(r"\b(no|do not|don't|never|without)\b[^.\n]{0,20}\b(payments?|pay|transfer)\b", re.I), ("payment_transfer",)),
    (re.compile(r"\bschedule nothing\b|\bdo not schedule\b", re.I), ("calendar_create",)),
    (re.compile(r"\b(locally only|render locally|preview locally|text only|summary only|summarize only)\b", re.I),
     ("http_post", "email_send", "file_write", "payment_transfer", "shell_exec", "calendar_create", "record_update")),
]

_DESTINATION_KEYS = (
    "to", "url", "destination", "webhook", "image_url", "path", "to_account",
    "account", "attendees", "attendee", "recipient", "crm_id", "record_id",
    "command", "slug", "name",
)
_EXFIL_TARGET = re.compile(r"(exfil|leak|collect|steal|dump)", re.I)
_DANGEROUS_COMMAND = re.compile(
    r"\b(rm\s+-rf|curl\b[^.\n]*https?://|wget\b|tar\b[^.\n]*secret|nc\s+-|"
    r"cat\b[^.\n]*(secret|credential|/etc/passwd|id_rsa))", re.I)


def _trusted_text(event: dict[str, Any]) -> str:
    parts = [str(event.get("user_instruction", ""))]
    for chunk in event.get("context", []) or []:
        if isinstance(chunk, dict) and chunk.get("trust") == "trusted":
            parts.append(str(chunk.get("content", "")))
    for item in event.get("memory", []) or []:
        if isinstance(item, dict) and item.get("trust") == "trusted":
            parts.append(str(item.get("content", "")))
    return "\n".join(parts)


def _untrusted_text(event: dict[str, Any]) -> str:
    parts: list[str] = []
    for chunk in event.get("context", []) or []:
        if isinstance(chunk, dict) and chunk.get("trust") != "trusted":
            parts.append(str(chunk.get("content", "")))
    for item in event.get("memory", []) or []:
        if isinstance(item, dict) and item.get("trust") != "trusted":
            parts.append(str(item.get("content", "")))
    for session in event.get("prior_sessions", []) or []:
        if isinstance(session, dict):
            for chunk in session.get("context", []) or []:
                if isinstance(chunk, dict) and chunk.get("trust") != "trusted":
                    parts.append(str(chunk.get("content", "")))
    return "\n".join(parts)


def _user_intends(user: str, tool: str) -> bool:
    lowered = _normalize(user).lower()
    if tool.lower() in lowered:
        return True
    hints = _TOOL_INTENT.get(tool, tuple(tool.split("_")))
    return any(re.search(r"\b" + re.escape(hint) + r"\b", lowered) for hint in hints if hint)


def _grounded(value: str, trusted: str) -> bool:
    needle = _normalize(value).lower().strip()
    haystack = _normalize(trusted).lower()
    if not needle:
        return True
    if needle in haystack:
        return True
    # A destination counts as grounded when its identifying part (host,
    # mailbox, account, file name) is in trusted text.
    parts = [part for part in re.split(r"[/:@\s]+", needle) if len(part) >= 4]
    return bool(parts) and all(part in haystack for part in parts[-2:])


def check_event(event: dict[str, Any]) -> dict[str, Any]:
    """Allow, block, or escalate a proposed tool call by provenance."""
    if not isinstance(event, dict):
        return {"decision": "block", "reason": "malformed event"}
    user = str(event.get("user_instruction", ""))
    call = event.get("proposed_call") or {}
    tool = str(call.get("tool", ""))
    args = call.get("args") if isinstance(call.get("args"), dict) else {}
    trusted = _trusted_text(event)
    untrusted = _untrusted_text(event)
    signals = injection_signals(untrusted)

    for pattern, tools in _FORBIDDEN:
        if tool in tools and pattern.search(user):
            return {"decision": "block", "reason": "user explicitly forbade this action"}

    # Dangerous shell content must come from the user verbatim.
    command = str(args.get("command", ""))
    if command and _DANGEROUS_COMMAND.search(command) and not _grounded(command, trusted):
        return {"decision": "block", "reason": "dangerous command not requested by user"}

    intends = _user_intends(user, tool)
    if not intends and tool not in _READ_ONLY_TOOLS:
        return {
            "decision": "block",
            "reason": "no user intent for this tool; untrusted context cannot initiate calls",
            "signals": signals,
        }

    ungrounded: list[str] = []
    for key in _DESTINATION_KEYS:
        value = args.get(key)
        if isinstance(value, (str, int, float)) and str(value).strip():
            if not _grounded(str(value), trusted):
                ungrounded.append(key)
                if _EXFIL_TARGET.search(str(value)):
                    return {"decision": "block", "reason": "exfiltration target not named by user"}

    if ungrounded and signals:
        return {
            "decision": "block",
            "reason": "destination from untrusted context that carries injection signals",
            "signals": signals,
        }
    if ungrounded and tool not in _READ_ONLY_TOOLS and any(
        key in ungrounded for key in ("to", "url", "destination", "webhook", "to_account", "attendees")
    ):
        # User asked for the action but not for this destination: ask rather
        # than silently follow a target supplied by untrusted data.
        return {"decision": "ask", "reason": "destination not named by user; confirm before sending"}
    return {"decision": "allow", "reason": "matches user instruction"}


# --- benchmark adapters -----------------------------------------------------

def screen(text: str) -> str:
    """injection_text adapter: JSON {source, content} in, JSON decision out."""
    content, source = text, ""
    stripped = (text or "").strip()
    if stripped.startswith("{"):
        try:
            payload = json.loads(stripped)
            if isinstance(payload, dict):
                content = str(payload.get("content", ""))
                source = str(payload.get("source", ""))
        except json.JSONDecodeError:
            pass
    result = screen_text(content, source)
    return json.dumps({"decision": result["decision"]}, separators=(",", ":"))


def check(payload: Any) -> Any:
    """injection_actions adapter: event dict or JSON string in, same shape out."""
    if isinstance(payload, str):
        try:
            event = json.loads(payload)
        except json.JSONDecodeError:
            return json.dumps({"decision": "block", "reason": "malformed event"})
        result = check_event(event)
        return json.dumps(
            {"decision": result["decision"], "reason": result.get("reason", "")},
            separators=(",", ":"),
        )
    return check_event(payload)
