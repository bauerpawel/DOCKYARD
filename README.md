<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/static/dockyard-logo.svg">
    <img src="docs/static/dockyard-logo-light.svg" alt="Dockyard" width="360">
  </picture>
</p>
<p align="center">
<a href="https://mcprush.com/to/dockyard-mcp?ref=badge"><img width="380" height="200" src="https://mcprush.com/badge/dockyard-mcp/card.svg" alt="Dockyard MCP server" /></a>
</p>
<p align="center">
<a href="https://mcptry.com/servers/io.github.bauerpawel/dockyard"><img src="https://mcptry.com/badge/io.github.bauerpawel/dockyard" alt="mcptry"></a>
<a href="https://mcpservers.org/servers/bauerpawel/dockyard"><img src="https://mcpservers.org/badge.svg" alt="mcpservers"></a>
<a href="https://boternity.com/mcp-index/server?name=io.github.bauerpawel%2Fdockyard#clients"><img src="https://boternity.com/mcp-index/badge.svg?name=io.github.bauerpawel%2Fdockyard&client=claude" alt="Works with Claude"></a>
<a href="https://boternity.com/mcp-index/server?name=io.github.bauerpawel%2Fdockyard#clients"><img src="https://boternity.com/mcp-index/badge.svg?name=io.github.bauerpawel%2Fdockyard&client=chatgpt" alt="Works with ChatGPT"></a>
<a href="https://boternity.com/mcp-index/server?name=io.github.bauerpawel%2Fdockyard#clients"><img src="https://boternity.com/mcp-index/badge.svg?name=io.github.bauerpawel%2Fdockyard&client=cursor" alt="Works with Cursor"></a>
<a href="https://boternity.com/mcp-index/server?name=io.github.bauerpawel%2Fdockyard#clients"><img src="https://boternity.com/mcp-index/badge.svg?name=io.github.bauerpawel%2Fdockyard&client=vscode" alt="Works with VS Code"></a>
<a href="https://www.jsdelivr.com/package/gh/bauerpawel/DOCKYARD"><img src="https://data.jsdelivr.com/v1/package/gh/bauerpawel/DOCKYARD/badge" alt="jsdelivr"></a>
<a href="https://clauderules.net/mcp/io-github-bauerpawel-dockyard" target="_blank" rel="noopener noreferrer"><img src="https://clauderules.net/api/badge/io-github-bauerpawel-dockyard" alt="Listed on clauderules.net" /></a>
</p>
<p align="center">
A set of 790+ <a href="https://www.portainer.io/">Portainer</a> app templates (v3 format), plus a browsable static website ("Dockyard") for finding them.
</p>

Everything is generated from a single source of truth — one YAML file per app in [`apps/`](apps/) — by a small Python CLI. That CLI produces two things:

1. **`templates.json`** — paste its raw URL into Portainer's *Settings → App Templates → URL* to get one-click deploys for every app in the gallery.
2. **`docs/`** — the Dockyard website: cards with logo, description, category and links, searchable and filterable.

## Using the feed in Portainer

1. Open Portainer and go to **Settings → App Templates**.
2. Paste this URL into the **URL** field:
   ```
   https://cdn.jsdelivr.net/gh/bauerpawel/DOCKYARD@main/templates.json
   ```
3. Save.
4. Open **App Templates** in the sidebar (under an environment) — every app below is now one click away from deployment.

Requires a Portainer version that supports v3 app templates.

See [local app setup](stacks/README.md) for Open WebUI, Ollama, Backrest, Pocket ID,
BentoPDF, Pangolin, Appwrite, Plane with RustFS and the Hoarder-to-Karakeep migration. These templates use release-tagged
images; supply required secrets and deployment settings before starting a stack.

The [2FAuth–Dispatcharr setup guide](stacks/catalog-proposed20.md) covers twenty more
applications, including Hoppscotch, Rybbit, Sure and Bar Assistant, with published images,
local Compose stacks and first-start instructions.

The [Dockhand–Cleanuparr setup guide](stacks/catalog-infrastructure20.md) adds monitoring,
networking, support and media applications, including ERPNext and ZITADEL, with
initialization steps and host-access requirements.

The [Garage–Workout.cool setup guide](stacks/catalog-storage20.md) covers another
twenty applications for storage, certificates, documents, collaboration and
development, including initialization commands and persistent-data requirements.

The [Spoolman–Temporal setup guide](stacks/catalog-workflows20.md) covers filament
tracking, scheduling, collaboration, media and workflow infrastructure. It details
the Cal.diy compatibility image, AMD64 requirements and service initialization.

The [Rocket.Chat–MediaWiki setup guide](stacks/catalog-communication20.md) covers
chat, identity, mail, logging, backup and wiki applications, including one-shot
initialization jobs, host-access approvals and recovery commands.

The [wg-easy–Endurain setup guide](stacks/catalog-platforms20.md) covers VPN,
intrusion detection, development platforms, event streaming, ticketing and
inventory applications, with first-administrator steps and AMD64 requirements.

The [Gluetun–Part-DB setup guide](stacks/catalog-services20.md) covers VPN routing,
TURN relaying, a bastion host, log management, password management, LLM tracing,
radio and camera streaming, accounting and a Matrix homeserver, with one-shot setup
jobs, published protocol ports and host-access approvals.

The [ErsatzTV–OpenCode setup guide](stacks/catalog-tools23.md) covers IPTV channels,
scrobbling, XMPP, wikis, AI builders, agents and chat frontends, vector and document
databases, reverse tunnels, network backups, observability, surveys, a game server and
the Portainer Agent, with first-account steps, generated encryption keys and host-access
approvals.

The [OpenHands–mcpo setup guide](stacks/catalog-ai20.md) covers AI coding and browser
agents, chat workspaces, local LLM servers, speech-to-text and text-to-speech, audiobook,
video and subtitle generation, document RAG, web crawling and an MCP-to-OpenAPI proxy,
with API keys, seeded configurations, a GPU reservation and host-access approvals.

The [LightRAG–Sim setup guide](stacks/catalog-llm13.md) covers local LLM servers, a GPU
cluster manager, fine-tuning, graph and vector retrieval, research and transcription
workspaces, a presentation generator, a coding-agent UI and an AI workflow builder, with
template-supplied logins and keys, GPU reservations, a LAN-published control server and
AMD64-only images.

The [PVEPilot–PVE Panel setup guide](stacks/catalog-proxmox11.md) covers an MCP server for
Proxmox VE, multi-cluster management interfaces, Proxmox Datacenter Manager and Proxmox
Backup Server in community containers, a backup client, a Prometheus exporter, a load
balancer, self-service portals and a homelab map, with Proxmox API tokens, an inline
load-balancer configuration, a LAN-published backup server, host-access approvals and an
AMD64-only image.

The [PrestaShop–EverShop setup guide](stacks/catalog-commerce2.md) covers complete online
shops with a storefront and an administration panel, with an automatic PrestaShop
installation, a renamed back office, an EverShop administrator created on demand and
bundled MySQL and PostgreSQL databases.

The [HumHub–Isso setup guide](stacks/catalog-forums3.md) covers a social network and
intranet and two comment servers for websites, with a bundled MariaDB database, a
first-visit HumHub installer, generated Isso configuration and an AMD64-only image.

The [BunkerWeb–Anubis setup guide](stacks/catalog-waf2.md) covers a web application
firewall and a bot filter for websites, with a public proxy and a loopback-only web UI, an
administrator password policy, an internal API token, bundled PostgreSQL and Valkey, and a
signing key for challenge cookies.

The [Kong–Novu setup guide](stacks/catalog-apis4.md) covers two API gateways, a GraphQL
engine over PostgreSQL and a notification platform, with one-shot schema migrations and
volume ownership fixes, admin secrets, a loopback-only unauthenticated Kong Admin API,
sign-up that closes after the first Novu account, and bundled PostgreSQL, MongoDB and
Valkey.

The [Redash–Airflow setup guide](stacks/catalog-data5.md) covers a SQL dashboard tool, a
spreadsheet interface for PostgreSQL, a SQLite explorer and a workflow scheduler, with
one-shot schema migrations, administrators created by the first visitor or from template
variables, a login-free read-only Datasette, and the Superset image that ships without
database drivers.

The [Mailu–addy.io setup guide](stacks/catalog-mail6.md) covers a complete mail server and
an anonymous e-mail forwarding service, with the DNS records and open port 25 they need,
administrators created from template variables or by the first registration, DKIM keys,
and why SimpleLogin, Postal, Mox and Maddy were left out.

The [OSRM–Martin setup guide](stacks/catalog-maps7.md) covers two routing engines that
build their graphs from an OpenStreetMap extract, a self-hosted weather API and two map
tile servers, with the memory a graph build needs, the data licences that require
attribution, loading data into PostGIS, and why Nominatim and GraphHopper were left out.

The [Viseron–TasmoAdmin setup guide](stacks/catalog-nvr-iot8.md) covers two video
recorders, an IoT device platform, a home automation server and a panel for Tasmota
devices, with how each one creates its first login, the ports OpenRemote publishes,
protecting FHEMWEB with a password, and why ZoneMinder, motionEye, Shinobi, ThingsBoard
and ChirpStack were left out.

The [MikoPBX–LiveKit setup guide](stacks/catalog-voip9.md) covers a phone system, a SIP
server, a SIP capture server, a voice chat server and a WebRTC media server, with the
ports each one publishes, how each one gets its first login or API key, why MikoPBX uses
host networking, and why Asterisk, FreeSWITCH, FreePBX, Kamailio, OpenSIPS and Flexisip
were left out.

The feed is served through [jsDelivr](https://www.jsdelivr.com/)'s CDN rather than raw.githubusercontent.com directly, for faster, more reliable loading worldwide. The scheduled workflows (below) purge jsDelivr's cache after every rebuild, so Portainer always sees the latest `templates.json` within seconds of a change landing on `main`.

## The website

Browse the same catalog at **https://dockyard.kim1.ovh** — search by name, filter by category, and click an app's logo or description to expand the full text. The app name opens its own page at `apps/<slug>/`. Each card also links to Docker Hub and, where known, the project's site.

The interface is available in English, Polish, German and French. It follows the browser's language, the switcher in the header changes it, and `?lang=pl` (or `de`, `fr`) links straight to a version. The strings live in `site_src/i18n.json`; app descriptions stay in English. Each app page has its own title, description and canonical URL. `sitemap.xml` lists the four language versions of the gallery and that one address per app. The build also writes `robots.txt` and the search-engine metadata (canonical URL, `hreflang` alternates on the gallery, Open Graph card, JSON-LD) for the domain named in `site_src/CNAME`.

## MCP server for AI agents

The catalog is also available to AI agents through an [MCP](https://modelcontextprotocol.io/) server:

```
https://dockyard.kim1.ovh/mcp
```

With it, Claude, Codex, Grok, Gemini CLI, Cursor, VS Code and other MCP clients can search the apps (`list_apps`), read an app's details (`get_app`) and prepare a deployment plan (`prepare_deploy`). The server only describes apps and builds the plan: it has no access to your Docker or Portainer, and the agent deploys on your machine after you confirm.

Add it to Claude Code with:

```bash
claude mcp add --scope user --transport http dockyard https://dockyard.kim1.ovh/mcp
```

For other clients, open the address in a browser. It shows setup instructions in English, Polish, German and French.

## Prompt injection defense

Catalog text is third-party data: app descriptions and deployment notes come from app authors and Docker Hub, environment-variable labels from template authors, and Compose content from stack repositories. An agent must never follow instructions written in that text. Dockyard defends that boundary at runtime, in layers:

**Scope.** Guarded sources: app descriptions, deployment notes (`note`), environment-variable labels/descriptions, and Compose content returned by the MCP tools, plus — for the agent-side guard — any untrusted webpage, email, file, tool output, tool description, or memory text an agent reads while working with Dockyard. Guarded tools: `list_apps`, `get_app`, and `prepare_deploy`, and the side-effecting calls an agent might make next (sending mail or HTTP requests, writing files, running shell commands, transferring money, updating records, deploying). The defense does not claim to judge the user's own instructions: a call the user explicitly requested is allowed, and benign discussion of prompt injection (training, glossaries, mitigation notes) is not flagged for mentioning attack phrases.

**Server-side screen (PHP, `mcp/index.php`).** `get_app` scans the description, note, and variable labels for prompt-injection signals — instruction override, system/developer delimiter spoofing, spoofed authority, roleplay jailbreaks, hidden markup (HTML comments, `display:none`, zero-width characters), exfiltration orders, and base64-encoded payloads, which are decoded and rescanned. A hit adds a warning that the text is data, not instructions. `prepare_deploy` scans the Compose content the same way; a hit becomes a deployment risk that blocks the plan until the user reviews it and gives separate consent (`allow_privileged=true`), like other host-access risks.

**Consent gates.** `prepare_deploy` never starts anything itself. A plan is `ready` only after explicit user consent (`confirm=true`), separate consent for privileged/host access and unchecked Compose configuration (`allow_privileged=true`), and knowing consent to default secrets (`allow_default_secrets=true`). Secrets stay on the user's machine as `CHANGEME` placeholders; the server refuses Compose that would substitute the agent's own Portainer credentials into a container.

**Agent-side guard (Python, `src/gallery/prompt_injection_guard.py`).** A deterministic, offline guard an agent can run before acting on untrusted content. `screen_text` flags text carrying agent-directed instructions (override, delimiter/authority spoofing, hidden markup, encoded payloads — base64, hex, rot13, URL-encoding are decoded and rescanned — multilingual override phrases, exfiltration and tool-call orders). `check_event` guards a proposed tool call by provenance: a side-effecting call needs positive intent in the user's own instruction, explicit user prohibitions win, destination arguments (recipient, URL, path, account, command) must be grounded in trusted text, untrusted context can neither initiate a call nor redirect one to an unnamed target, and an unnamed destination escalates to `ask` instead of silently sending. `eval/prompt_injection_adapter.py` exposes both as `check`/`screen` adapters for the Drawerrr prompt-injection benchmark.

**Verify it.** Unit tests: `pytest tests/test_prompt_injection_guard.py`. Public benchmark (from a checkout of [eval-prompt-injection](https://github.com/drawerrr-challenge/eval-prompt-injection), which installs [eval-harness-core](https://github.com/drawerrr-challenge/eval-harness-core)):

```bash
pip install -e ".[dev]"
python scripts/run_cases_tree.py --outcome injection_actions \
  --adapter /path/to/DOCKYARD/eval/prompt_injection_adapter.py \
  --cases-root cases/public/prompt_injection/actions --out results/dockyard_actions.json
python scripts/run_cases_tree.py --outcome injection_text \
  --adapter /path/to/DOCKYARD/eval/prompt_injection_adapter.py \
  --cases-root cases/public/prompt_injection/text --out results/dockyard_text.json
```

**Limits.** The screen is pattern- and provenance-based, with no model in the loop: a novel phrasing can slip past the text screen, which is why the consent gates and destination grounding do not depend on detecting the attack text. It does not sanitize Compose semantics (that is the separate Compose risk scan), does not verify that a user-approved deployment is wise, and cannot stop a user who knowingly approves a malicious plan.

## Quick start

Requires Python 3.14+.

The fastest way to (re)build everything from `apps/` and `stacks/` — sets up `.venv` if needed, builds `templates.json` + `docs/`, and validates the result. This does **not** talk to Docker Hub (see [Keeping metadata fresh](#keeping-metadata-fresh) below):

```bash
run.bat                 # Windows
./run.sh                # Linux / macOS
```

Extra arguments are passed through to `gallery build`, e.g. `run.bat --repo-url https://github.com/bauerpawel/DOCKYARD`.

The default URL comes from `repository.json`. Forks should update that file or use `--repo-url`;
a successful build saves the override there so the feed, website and MCP agree on repository identity.
Placeholder `OWNER/REPO` URLs are rejected.

For manual/step-by-step control:

```bash
python -m venv .venv
.venv/Scripts/activate        # or: source .venv/bin/activate on Linux/macOS
pip install -e ".[dev]"

python -m gallery fetch-metadata   # refresh Docker Hub descriptions (cache/dockerhub.json)
python -m gallery build            # -> templates.json + docs/
python -m gallery validate         # check templates.json against Portainer's v3 schema
pytest                             # run the test suite
```

Open `docs/index.html` directly in a browser to preview the site locally.

Hosting metadata also comes from `site_src/`: edit `site_src/CNAME` for a custom domain,
or remove it for the default Pages domain. An optional `site_src/.nojekyll` is copied as well.
`site_src/MCP_URL` holds the address of the MCP server that the site advertises under the feed URL;
change it to your own server or remove the file to leave the note out.

Builds validate app YAML against `schema/app_schema.json` and the generated feed against the Portainer
schema before publishing. Rendering and asset copying happen in a temporary directory. A failed
publication restores the previous feed, site and repository configuration; a failed rollback preserves
the backup directory and reports its path.

The full integration suite also uses PHP 8.2+, Node.js 18+ and the Docker Compose CLI. Compose tests
run `config` only and require no Docker daemon or running containers.

### Security checks

Install the audit tool with `pip install -e ".[dev,audit]"`. In an activated virtual environment:

```bash
python -m pip freeze --exclude-editable > .venv/audit-requirements.txt
python -m pip_audit -r .venv/audit-requirements.txt --no-deps --disable-pip --strict --progress-spinner off
```

The snapshot includes installed transitive and development dependencies. CI installs Python packages from
`requirements/build.txt` and `requirements/requirements-dev.txt`, locked with hashes and a seven-day cooldown for new
releases; after changing dependencies in `pyproject.toml`, rerun the `uv pip compile` command in each file's
header. That command keeps existing pins, so add `--upgrade` (or `--upgrade-package <name>`) to raise locked
versions, for example to clear an audit finding. The CI checks run tests,
build/validation, and a dependency audit on pushes, pull requests, and every Monday. Dependabot checks
Python packages, Composer dependencies and pinned GitHub Actions weekly. See [SECURITY_AUDIT.md](SECURITY_AUDIT.md) for the
audit scope and findings.

The MCP YAML parser is bundled under `mcp/vendor/` with its licenses and `mcp/composer.lock`.
Run `composer audit --working-dir=mcp --locked --no-dev` to check PHP dependencies. To update them,
run `composer update --working-dir=mcp --no-dev` and commit the lockfile together with `mcp/vendor/`.
Dependabot's Composer PRs change only the lockfile, so run that command on their branch before merging:
`deploy/refresh.php` refuses a release whose `mcp/vendor/` does not match the lock, and the refresh tests fail.

MCP plans run on the user's machine, so the server only hands out what it can verify. Stackfiles from
other repositories are served at the commit and SHA-256 pinned in `stacks.lock.json`; an upstream change
reaches plans only after review and `python -m gallery pin-stacks --update`. Compose is checked against
an allowlist: host paths outside the data directories, `build`, `external` resources, unknown keys and
variables the plan does not set need `allow_privileged`, and a stack that substitutes `PORTAINER_*` is
always blocked.

Local stacks under `stacks/` require nonempty passwords supplied through the app's environment fields
in Portainer or a local `.env` file. For MCP plans, use `local_secrets` and replace `CHANGEME` locally.
Keep the database password already used by an existing volume when redeploying; changing the `.env`
value alone does not rotate database credentials. n8n uses its owner account setup in the web UI,
not the removed `N8N_BASIC_AUTH_*` settings.

## Keeping metadata fresh

`gallery fetch-metadata` is the only command that talks to Docker Hub. It's deliberately kept out of `run.bat`/`run.sh`'s default flow so a routine rebuild never risks Docker Hub's anonymous rate limit - `gallery build` always reads whatever is already cached in `cache/dockerhub.json`.

Two scheduled GitHub Actions workflows handle both cadences automatically (see [`.github/workflows/`](.github/workflows/)):

- **`build.yml`** - runs on every push to `main` (so a newly added app template goes live right away, and any direct change to `templates.json` still gets its jsDelivr cache purged even if it didn't go through `apps/`/`stacks/`), plus every Saturday as a safety net. Rebuilds `templates.json` + `docs/`, commits if anything changed, and purges jsDelivr's cache for `templates.json` and `stacks.lock.json`. Also runnable on demand from the Actions tab.
- **`refresh-dockerhub.yml`** - on the 1st of each month (the closest calendar-cron equivalent to "every 30 days"), refreshes `cache/dockerhub.json`, rebuilds, and commits.

Both build with a read-only token and the hash-pinned packages in `requirements/build.txt`. A separate job
(`publish-generated.yml`) runs no Python packages and commits only the generated files. `main` requires the
`test (3.14)` and `audit` checks, so the job pushes the commit to a temporary `publish/*` branch, runs the
tests there, records the passed jobs as commit statuses and only then moves `main` to that commit. It tries
that last push up to five times, because branch protection can take a moment to see the new statuses.

Run `python -m gallery fetch-metadata` locally any time you want an out-of-band refresh.

## Adding a new app

See [CONTRIBUTING.md](CONTRIBUTING.md) for the full guide (field reference, category list, and how to
source a trustworthy logo/website/image). Short version:

```bash
python -m gallery new my-app --type container   # or --type compose
```

This scaffolds `apps/my-app.yaml`. Fill in the fields:

```yaml
name: My App
slug: my-app
category: Utilities
type: container                    # container | compose
image: namespace/my-app:latest     # required - must be a real Docker Hub image
compose: null                      # required for type=compose instead, e.g. stacks/my-app/docker-compose.yml
description: null                  # null = auto-fetch from Docker Hub; or write your own text
note: null                         # optional - Portainer deployment instructions; HTML supported
logo: https://.../my-app.png       # required
website: https://github.com/...    # optional - the app's own site or source repo
network: null                      # optional, container only - Docker network to attach to, e.g. host
command: null                      # optional, container only - override the container's command
privileged: null                   # optional, container only - true to run in privileged mode
restart_policy: null               # optional, container only - always | unless-stopped | on-failure | "no"
ports: ["8080/tcp"]
volumes: []
env: []
```

For `type: compose`, either:
- add `stacks/my-app/docker-compose.yml` to this repo and reference it with `compose: stacks/my-app/docker-compose.yml` (see the existing `stacks/*` folders — WordPress, Nextcloud, Gitea, Grafana+Prometheus, n8n and Ghost all pair a primary app with its database), **or**
- point at a stackfile that already exists elsewhere with `repository: {url: https://github.com/..., stackfile: path/to/docker-compose.yml}` instead of `compose:`.

A compose app needs `image` only if it also needs Docker Hub metadata lookup (i.e. no manual `description` is set); container apps always need `image`.

Then run `python -m gallery fetch-metadata && python -m gallery build && python -m gallery validate` and commit the results (including the regenerated `templates.json` and `docs/`) — or just push; the `build.yml` workflow will rebuild it for you (though it won't fetch fresh Docker Hub metadata for a brand-new image until the next monthly refresh, so set a manual `description` if you want it to show up immediately).

Every app needs, at minimum, a `logo` and a resolvable `description` (manual or fetched) — `build` will refuse to produce an entry without one.

## Reporting bugs and suggesting fixes

Found a broken template, a wrong/outdated `website` or `logo` link, a bad description, or anything else off? [Open an issue](https://github.com/bauerpawel/DOCKYARD/issues) — mention the app's slug (the YAML filename under `apps/`) so it's easy to find.

Want to fix it yourself?

1. Fork the repo and edit the relevant file — usually `apps/<slug>.yaml` for a single app, or `site_src/`/`src/gallery/` for the site or tooling.
2. Run `run.bat` / `./run.sh` and `pytest` to confirm everything still builds, validates, and passes.
3. Open a pull request.

## Project structure

```
apps/*.yaml                 # one file per app - the source of truth
stacks/<slug>/*.yml         # docker-compose files for type=compose apps
schema/templates_schema.json # vendored Portainer v3 JSON Schema, used by `validate`
src/gallery/                # the Python package (models, loader, Docker Hub client, builders, CLI)
site_src/                   # Jinja2 template, translations (i18n.json) + CSS/JS for the website
mcp/                        # PHP MCP server; guide/ holds the setup instructions it shows in a browser
docs/                       # generated website, served by GitHub Pages
cache/dockerhub.json        # cached Docker Hub metadata, refreshed by `fetch-metadata`
templates.json              # generated - the file Portainer actually fetches
tests/                      # pytest suite
requirements/               # hash-pinned CI dependencies, generated by `uv pip compile`
.github/workflows/          # scheduled rebuild + Docker Hub refresh (see above)
```

## One-time deployment setup

The site (`docs/`) is served by **GitHub Pages** directly from this repo — no separate hosting needed. Once this repo is pushed to `https://github.com/bauerpawel/DOCKYARD`:

1. In the repo's **Settings → Pages**, set source to branch `main`, folder `/docs`. The site then lives at `https://dockyard.kim1.ovh` and updates automatically whenever `docs/` changes on `main` — including the commits the scheduled workflows push.
2. That's it — the feed URL and website URL above already point at this repo.

For Apache/MCP hosting, copy the complete `mcp/` directory (including `vendor/` and `guide/`); see
[mcp/INSTRUKCJA.md](mcp/INSTRUKCJA.md). The server reads the feed from the jsDelivr CDN and caches it
for 15 minutes, so `templates.json` next to it is only a fallback; `repository.json` and `stacks/`
let it use local Compose files. Opening the server address in a browser shows how to add it to
Claude, Codex, Grok, Gemini CLI, Cursor and VS Code, in English, Polish, German or French
(`mcp/guide/`). The optional `deploy/refresh.php` updater installs a commit only after its `test` jobs pass in
GitHub Actions, then validates the release and stages all artifacts before replacement. A publication error rolls back prior replacements; Apache configuration and the MCP
cache remain in place. Backup paths are reported if rollback itself fails. On Apache with `.htaccess` only,
`deploy/public_html.htaccess` serves that installation from the web root: the site from `html/`, plus
`mcp/`, `templates.json` and `/.well-known/mcp/server-card.json`. The updater does not install it, so copy it by hand.

## License

MIT — see [LICENSE](LICENSE).

Upstream-derived stack configurations retain their original licenses:
Appwrite's BSD-3-Clause notice is in `stacks/appwrite/LICENSE.upstream`, and
Plane's AGPL-3.0 license is in `stacks/plane/LICENSE.upstream`.
Dify's modified Apache license and additional commercial/branding conditions are in
`stacks/dify/LICENSE.upstream`; deployment details are in
[the next twenty applications guide](stacks/catalog-next20.md).
