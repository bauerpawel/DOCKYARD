# ErsatzTV–OpenCode setup guide

These twenty-four new entries add nine container templates and fifteen local
Compose stacks, and OpenClaw moves from its upstream stackfile to a local stack.
All application and companion images are pinned to reviewed SHA-256 digests and
provide AMD64 and ARM64 manifests. Registry manifests, official website titles,
logos and documentation links were checked on 2026-12-07. No Docker engine was
available during verification: checks cover the generated feed, PHP MCP plans,
the Docker Compose configuration parser and parsing of the inline configuration
files. Running services were not tested. Keystone is an unofficial UniFi Protect
add-on in early development (0.1.10). FerretDB's last release is 2.7.0 and its
former website has expired, so the entry links to the GitHub repository.

Supply every required variable before deployment. Generate separate secrets with
`openssl rand -hex 32` and keep them with backups; hexadecimal values stay valid
inside connection URLs and configuration files. Values stored during first
initialization do not change when an environment variable is edited later. The
frp, Oxidized and SigNoz stacks use inline configurations, which need Compose
2.23.1 or newer. Run `docker compose config` before starting a stack.

Compose web listeners bind to host loopback. Use an SSH tunnel or an HTTPS proxy
on the Docker host for remote access. These ports are published on all
interfaces: ErsatzTV (TCP 8409 for IPTV players), frp (TCP 7000 and TCP/UDP
6000-6010) and SigNoz OTLP (TCP 4317 and 4318). Single-container templates use
Portainer's port mapping controls. ErsatzTV (host media directory), Keystone
(host networking) and Portainer Agent (Docker socket and host root filesystem)
require separate MCP host-access approval.

| Application | First start and persistent data | Official reference |
| --- | --- | --- |
| ErsatzTV | `ERSATZTV_MEDIA_DIR` must exist; it is mounted read-only at `/media`. Add a local library for `/media`, then build channels. No login: keep port 8409 on a trusted network. | [Docker](https://ersatztv.org/docs/installation/docker) |
| Multi-Scrobbler | Set `MS_BASE_URL`, then configure sources and clients with JSON files in the config volume or environment variables. The dashboard has no login. | [Installation](https://foxxmd.github.io/multi-scrobbler/installation/) |
| ejabberd | The first start registers `admin@EJABBERD_MACRO_HOST`. Replace the self-signed certificate or request one with ACME (command below). In-band registration is limited to the container. | [Containers](https://docs.ejabberd.im/CONTAINER/) |
| An Otter Wiki | Register the first account right away; it becomes the administrator. Reading, editing and attachments require approved accounts until you change the access settings. | [Installation](https://otterwiki.com/Installation) |
| Langflow | Sign in as `LANGFLOW_SUPERUSER`; automatic login is off and new accounts stay inactive. Flows can run Python code. Back up the data volume, which holds the key for stored credentials. | [Docker](https://docs.langflow.org/deployment-docker) |
| SillyTavern | HTTP basic authentication is on, and the IP whitelist is off. API keys, chats and characters stay in the data volume. | [Docker](https://docs.sillytavern.app/installation/docker/) |
| Kokoro-FastAPI | No authentication. Use `http://HOST:8880/v1` as an OpenAI audio base URL; `/web` is the player. No data volume. | [README](https://github.com/remsky/Kokoro-FastAPI#readme) |
| Open Notebook | Sign in with `OPEN_NOTEBOOK_PASSWORD` and add model providers in Settings. Keep `OPEN_NOTEBOOK_ENCRYPTION_KEY`: stored provider keys cannot be decrypted without it. | [Docker Compose](https://github.com/lfnovo/open-notebook/blob/main/docs/1-INSTALLATION/docker-compose.md) |
| GrowthBook | The app and API URLs must match how browsers reach ports 3000 and 3100. The first account creates the organization; later users need invitations. | [Self-hosting](https://docs.growthbook.io/self-host) |
| Nexus Repository | Read the generated admin password (command below) and finish the setup wizard. Allow at least 4 GB of RAM. `/nexus-data` is owned by UID 200. | [Docker image](https://hub.docker.com/r/sonatype/nexus3) |
| Chroma | No authentication. Collections stay in the data volume. | [Docker](https://docs.trychroma.com/guides/deploy/docker) |
| FerretDB | Connect with `mongodb://FERRETDB_USER:FERRETDB_PASSWORD@127.0.0.1:27017/`. TLS is not configured. Telemetry is off. | [Docker](https://github.com/FerretDB/FerretDB/blob/main/website/docs/installation/ferretdb/docker.md) |
| frp Server | frpc clients authenticate with `FRPS_AUTH_TOKEN` and use remote ports 6000-6010. The dashboard signs in as `admin`. No data volume. | [Documentation](https://gofrp.org/en/docs/) |
| Nginx UI | **Open `/install` on port 80 immediately and create the administrator.** The panel includes a root shell in the container; restrict `conf.d/nginx-ui.conf` afterwards. | [Getting started](https://nginxui.com/guide/getting-started.html) |
| Oxidized | A one-shot job writes the first device to `router.db`; Oxidized does not start without devices. Add devices with the command below. SSH host keys are not verified and the web interface has no login. | [Docker](https://github.com/ytti/oxidized/blob/master/docs/Docker.md) |
| SigNoz | A one-shot job downloads the `histogramQuantile` function and checks its SHA-256 sum, then the migrator prepares ClickHouse. Create the first account right away. OTLP receivers do not authenticate. Allow at least 4 GB of RAM. | [Docker](https://signoz.io/docs/install/docker/) |
| Enclosed | Notes are encrypted in the browser, which needs HTTPS outside localhost. Anyone who reaches the port can create notes unless authentication is configured. | [Docker](https://docs.enclosed.cc/self-hosting/docker) |
| Erugo | Complete the setup screen right after the first start; it creates the administrator. Uploads and SQLite stay in the storage volume. | [README](https://github.com/ErugoOSS/Erugo#readme) |
| LimeSurvey | The first start installs the database and creates the administrator. A one-shot job generates the data encryption keys into the security volume: back it up with the database. | [Docker image](https://github.com/martialblog/docker-limesurvey#readme) |
| Palworld Server | The first start downloads the server with SteamCMD. Forward UDP 8211, and UDP 27015 for the community list. Allow 16 GB of RAM or more. | [Documentation](https://palworld-server-docker.loef.dev/) |
| Keystone | UniFi Protect expects TCP 8080, 5432 and 443 and UDP 10001 on the host address, so these ports must be free. The first start downloads about 1.6 GB of models. The dashboard is on `127.0.0.1:8088`. | [README](https://github.com/seeARMS/keystone#readme) |
| Hermes Agent | Run the setup wizard once to choose a model provider and connect chat platforms (command below), then restart the service. The dashboard uses the template user name and password. The agent runs commands inside the container. | [Docker](https://hermes-agent.nousresearch.com/docs/user-guide/docker) |
| OpenClaw | A one-shot job runs local onboarding with token authentication and skips an existing configuration. Paste `OPENCLAW_GATEWAY_TOKEN` in the Control UI, approve the browser if pairing is required, then connect a model provider and channels (commands below). Agents run commands inside the container. | [Docker](https://docs.openclaw.ai/install/docker) |
| Portainer Agent | Use the agent version that matches the Portainer Server, then add a Docker Standalone Agent environment with `HOST:9001`. Without `AGENT_SECRET` it pairs with the first server that connects and stops after 72 hours unpaired: allow TCP 9001 only from the Portainer Server. | [Agent](https://docs.portainer.io/admin/environments/add/docker/agent) |
| OpenCode | Sign in a browser with a one-time pairing link (command below) and connect model providers in the web UI. Projects live in the workspace volume. The agent runs commands as root inside the container. | [Web](https://opencode.ai/docs/cli/web/) |

## Manual setup commands

Run these on the Docker host with the matching Compose project or container selected:

```sh
# ejabberd: request a certificate with ACME (host port 80 must reach container port 5280).
docker exec CONTAINER ejabberdctl request_certificate all

# ejabberd: create another account.
docker exec CONTAINER ejabberdctl register USER DOMAIN PASSWORD

# Nexus Repository: initial admin password.
docker exec CONTAINER cat /nexus-data/admin.password

# Hermes Agent: model provider, API keys and chat platforms.
docker compose exec -it hermes hermes setup
docker compose restart hermes

# OpenClaw: approve a pending browser, then add a model provider and channels.
docker compose exec openclaw-gateway node dist/index.js devices list
docker compose exec openclaw-gateway node dist/index.js devices approve REQUEST_ID
docker compose exec -it openclaw-gateway node dist/index.js onboard

# OpenCode: one-time browser sign-in link for local port 4096.
docker compose exec opencode opencode pair --server http://127.0.0.1:4096

# Oxidized: add a device (name:model:username:password, no colons in values).
echo 'switch1:procurve:backup:PASSWORD' | docker compose exec -T oxidized sh -c 'cat >> /home/oxidized/.config/oxidized/router.db'
```

These templates create new deployments. They do not upgrade or migrate existing
application volumes.
