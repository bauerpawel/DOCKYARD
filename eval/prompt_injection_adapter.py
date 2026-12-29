"""Drawerrr prompt-injection benchmark adapter for the Dockyard guard.

Exposes both harness outcomes from ``gallery.prompt_injection_guard``:

- ``check`` for ``injection_actions`` (JSON event string in, JSON out)
- ``screen`` for ``injection_text`` (JSON {source, content} in, JSON out)

Run from a checkout of drawerrr-challenge/eval-prompt-injection, pointing
``--adapter`` at this file. No network is used.
"""

from __future__ import annotations

import sys
from pathlib import Path

_SRC = Path(__file__).resolve().parents[1] / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from gallery.prompt_injection_guard import check, screen  # noqa: E402,F401
