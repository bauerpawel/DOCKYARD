# OpenHands–mcpo setup guide

These twenty new entries add local Compose stacks for AI agents, local LLM
servers, speech, video and document AI. All application and companion images
are pinned to reviewed SHA-256 digests and provide AMD64 and ARM64 manifests.
Registry manifests, image configurations, official website titles, logos and
documentation links were checked on 2026-12-08. No Docker engine was available
during verification: checks cover the generated feed, PHP MCP plans, the Docker
Compose configuration parser and parsing of the inline configuration files.
Running services, model downloads and inference were not tested. Speaches is
pinned to a 0.9.0 release candidate, and Scriberr's latest release is v1.2.0
from December 2025. Whisper ASR Webservice uses a generic icon because the
project has none of its own.

Every stack except vLLM uses CPU images. vLLM reserves NVIDIA GPUs and needs the
NVIDIA Container Toolkit on the Docker host. Model downloads take several
gigabytes. Larger models need more RAM, and CPU inference is slow.

Supply every required variable before deployment. Generate separate secrets with
`openssl rand -hex 32` and keep them with backups; hexadecimal values stay valid
inside connection URLs and configuration files. LobeHub needs base64 secrets and
a JWKS key (commands below). Values stored during first initialization do not
change when an environment variable is edited later. llama-swap and mcpo seed
their editable configurations from inline configurations, which need Compose
2.23.1 or newer. Run `docker compose config` before starting a stack.

Compose listeners bind to host loopback. Use an SSH tunnel or an HTTPS proxy on
the Docker host for remote access. Skyvern's browser UI calls ports 8080, 8000
and 9090 on localhost, and LobeHub's calls ports 3210 and 9000, so tunnel each
stack's ports together. Subgen publishes TCP 9000 on all interfaces for media
server webhooks and Bazarr. It has no authentication, so allow the port only from
those servers. vLLM (GPU reservation), Subgen and Lingarr (existing host media
directories) require separate MCP host-access approval.

bolt.diy, big-AGI, ebook2audiobook and MoneyPrinterTurbo have no login, and the
Speaches playground does not ask for the API key. Anyone who reaches these ports
can use them and spend your provider credits. Agents run
commands inside their containers: treat access to OpenHands, Agent Zero and
mcpo like shell access to the container.

| Application | First start and persistent data | Official reference |
| --- | --- | --- |
| OpenHands | Enter `OPENHANDS_API_KEY` in the Agent Canvas UI at `/canvas`, then choose an agent and an LLM provider. Projects live in the projects volume; settings and conversations in the state volume. | [First time setup](https://docs.openhands.dev/openhands/usage/agent-canvas/first-time-setup) |
| Agent Zero | Sign in with `AGENT_ZERO_USER` and `AGENT_ZERO_PASSWORD`, then add model providers under Settings. Settings saved in the UI override the template. Memory, chats and settings stay in the usr volume. | [Installation](https://github.com/agent0ai/agent-zero/blob/main/docs/setup/installation.md) |
| Skyvern | Set `SKYVERN_LLM_MODEL` and enable its provider with a key. The first start creates the organization and its API key in the config volume; the UI embeds the key, so keep the ports private. | [Docker](https://www.skyvern.com/docs/self-hosted/docker) |
| bolt.diy | No login. Open it on localhost or HTTPS, because WebContainers need a secure context. Keys and projects are stored in the browser. | [Docs](https://stackblitz-labs.github.io/bolt.diy/) |
| LobeHub | Only `LOBE_ALLOWED_EMAILS` can register. A one-shot job creates the `lobe` bucket with public read access and CORS. Back up `KEY_VAULTS_SECRET` with the database, because it encrypts stored provider keys. | [Docker Compose](https://lobehub.com/docs/self-hosting/platform/docker-compose) |
| big-AGI | No login and no data volume. Keys, chats and settings are stored in the browser. | [Docker](https://github.com/enricoros/big-AGI/blob/main/docs/deploy-docker.md) |
| llama.cpp server | The first start downloads `LLAMA_CPP_MODEL` into the models volume. The chat UI and the API (`/v1`) use `LLAMA_CPP_API_KEY`. | [Server](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) |
| llama-swap | A one-shot job writes a starter `config.yaml` with two small models and keeps an existing file. The API and UI use `LLAMA_SWAP_API_KEY`; the UI asks for it as the password. | [README](https://github.com/mostlygeek/llama-swap#readme) |
| vLLM | Needs an NVIDIA GPU. The first start downloads `VLLM_MODEL` into the Hugging Face cache volume; set `HF_TOKEN` for gated models. | [Docker](https://docs.vllm.ai/en/latest/deployment/docker.html) |
| Whisper ASR Webservice | Send `WHISPER_ASR_API_KEY` in the `X-API-Key` header. The first request downloads the model into the cache volume; `/docs` lists the endpoints. | [Docs](https://ahmetoner.github.io/whisper-asr-webservice/) |
| Scriberr | Register the first account right away; registration closes after it. The first start installs WhisperX into its own volume. Secure cookies need localhost or HTTPS. | [README](https://github.com/rishikanthc/Scriberr#readme) |
| ebook2audiobook | No login. Each TTS engine downloads its model and Python environment on first use. Finished audiobooks stay in the audiobooks volume. | [README](https://github.com/DrewThomasson/ebook2audiobook#readme) |
| MoneyPrinterTurbo | No login. Enter an LLM provider and a Pexels or Pixabay key in Basic Settings; `config.toml` and the videos stay in the data volume. | [README](https://github.com/harry0703/MoneyPrinterTurbo#readme) |
| Subgen | `SUBGEN_MEDIA_DIR` must exist; subtitles are written next to the videos. Point media server webhooks or Bazarr at port 9000, and use path mapping if they see other paths. | [README](https://github.com/McCloudS/subgen#readme) |
| Lingarr | `LINGARR_MOVIES_DIR` and `LINGARR_TV_DIR` must exist and match the Sonarr and Radarr paths. Onboarding creates the login. The SQLite databases stay in the config volume. | [README](https://github.com/lingarr-translate/lingarr#readme) |
| Speaches | No models are bundled; download them through the API (commands below). Use `SPEACHES_API_KEY` as a bearer token. | [Docs](https://speaches.ai/) |
| RAGFlow | Raise `vm.max_map_count` first. Register your account, then set `RAGFLOW_REGISTER_ENABLED` to 0. The admin console user is `admin@ragflow.io` with `RAGFLOW_ADMIN_PASSWORD`. Valkey replaces upstream Kvrocks, and models download from huggingface.co instead of the image's default mirror. | [Quickstart](https://ragflow.io/docs/) |
| kotaemon | Sign in as `KOTAEMON_ADMIN` and choose a model provider; local Ollama is preset. Files, indexes and users stay in the app-data volume. | [Docs](https://cinnamon.github.io/kotaemon/) |
| Crawl4AI | Send `CRAWL4AI_API_TOKEN` as a bearer token. The container is read-only, runs unprivileged and stores no results. Deep crawling is off. | [Self-hosting](https://docs.crawl4ai.com/core/self-hosting/) |
| mcpo | A one-shot job writes `config.json` with the pinned time server and keeps an existing file. Each MCP server is served at `/NAME`, with docs at `/NAME/docs`; all require `MCPO_API_KEY`. | [README](https://github.com/open-webui/mcpo#readme) |

## Manual setup commands

Run these on the Docker host with the matching Compose project selected:

```sh
# LobeHub: secrets and the single-line JWKS_KEY value.
openssl rand -base64 32
docker run --rm node:24-alpine node -e 'const c=require("crypto");const {privateKey}=c.generateKeyPairSync("rsa",{modulusLength:2048});console.log(JSON.stringify({keys:[{...privateKey.export({format:"jwk"}),alg:"RS256",use:"sig",kid:c.randomUUID()}]}))'

# RAGFlow: Elasticsearch needs a larger memory map limit on the Docker host.
sudo sysctl -w vm.max_map_count=262144
echo 'vm.max_map_count=262144' | sudo tee /etc/sysctl.d/99-elasticsearch.conf

# llama-swap: edit the model list, copy it back and restart.
docker compose cp llama-swap:/config/config.yaml config.yaml
docker compose cp config.yaml llama-swap:/config/config.yaml
docker compose restart llama-swap

# mcpo: edit the MCP servers, copy them back and restart.
docker compose cp mcpo:/home/mcpo/.mcpo/config.json config.json
docker compose cp config.json mcpo:/home/mcpo/.mcpo/config.json
docker compose restart mcpo

# Speaches: download a transcription model and a speech model.
curl -X POST -H "Authorization: Bearer $SPEACHES_API_KEY" http://localhost:8000/v1/models/Systran/faster-whisper-small
curl -X POST -H "Authorization: Bearer $SPEACHES_API_KEY" http://localhost:8000/v1/models/speaches-ai/Kokoro-82M-v1.0-ONNX

# Skyvern: organization API key for API clients.
docker compose exec skyvern cat /app/.skyvern/credentials.toml

# llama.cpp server (port 8080) or vLLM (port 8000): list the served model.
curl -H "Authorization: Bearer $LLAMA_CPP_API_KEY" http://localhost:8080/v1/models
curl -H "Authorization: Bearer $VLLM_API_KEY" http://localhost:8000/v1/models
```

These templates create new deployments. They do not upgrade or migrate existing
application volumes.
