# LightRAG–Sim setup guide

These thirteen entries add local Compose stacks for local LLM servers, a GPU
cluster manager, fine-tuning, graph and vector retrieval, research and
transcription workspaces, a presentation generator, a coding-agent UI and an AI
workflow builder. All application and companion images are pinned to reviewed
SHA-256 digests. SurfSense and the Text Generation Web UI image provide AMD64
manifests only; every other image provides AMD64 and ARM64 manifests. Registry
manifests, image configurations, official website titles, logos and
documentation links were checked on 2026-12-10. No Docker engine was available
during verification: checks cover the generated feed, PHP MCP plans, the Docker
Compose configuration parser and parsing of the inline txtai configuration.
Running services, model downloads, training and inference were not tested.
Unsloth Studio and Presenton are pinned to beta releases. Text Generation Web UI
uses the community image by Atinoda (v4.8), because the upstream project
publishes no image.

SGLang and Unsloth Studio reserve all NVIDIA GPUs and need the NVIDIA Container
Toolkit on the Docker host; their images are about 16 GB and 12 GB. GPUStack runs
only the control server here; GPU workers join it from other hosts. Every other
stack uses CPU images. Model downloads take several gigabytes, larger models need
more RAM, and CPU inference is slow.

Supply every required variable before deployment. Generate separate secrets with
`openssl rand -hex 32` and keep them with backups; hexadecimal values stay valid
inside connection URLs, launcher arguments and configuration files. Sim's
`SIM_ENCRYPTION_KEY` must be 64 hexadecimal characters, which is what that
command prints. Values stored during first initialization (the GPUStack, Unsloth,
Speakr and Presenton admin passwords, the Sim encryption keys and database
passwords) do not change when an environment variable is edited later. SurfSense
applies its password at every start. The txtai configuration is inline, which
needs Compose 2.23.1 or newer. Run `docker compose config` before starting a
stack.

Compose listeners bind to host loopback. Use an SSH tunnel or an HTTPS proxy on
the Docker host for remote access. Sim's browser UI calls ports 3000 and 3002 on
localhost, so tunnel both. GPUStack publishes its port on all interfaces, because
workers on other hosts register through it: allow the port only from your
network, or put an HTTPS proxy in front. SGLang and Unsloth Studio (GPU
reservations) require separate MCP host-access approval.

mistral.rs has no authentication: anyone who reaches its port can use the model.
OpenChamber's agent and Unsloth's JupyterLab run commands inside their
containers: treat access to them like shell access to the container. Local
Deep Research, Sim, LightRAG, Speakr and Presenton reach Ollama on the Docker
host through `host.docker.internal`; on Linux, Ollama must listen on an address
the containers can reach, such as `0.0.0.0` behind a firewall or the Docker
bridge address.

| Application | First start and persistent data | Official reference |
| --- | --- | --- |
| LightRAG | Pull the LLM and embedding models first. Sign in as `admin` with `LIGHTRAG_ADMIN_PASSWORD`; API clients send `LIGHTRAG_API_KEY` in `X-API-Key`, and Ollama clients use it as their API key. Choose the embedding model and dimension before indexing. The graph and indexes stay in the rag-storage volume. | [API server](https://github.com/HKUDS/LightRAG/blob/main/docs/LightRAG-API-Server.md) |
| GPUStack | Sign in as `admin` with `GPUSTACK_ADMIN_PASSWORD`. Add a Docker cluster and run its Add Worker command on each GPU host with this server's LAN address. Create API keys for OpenAI clients at `/v1`. The data volume holds the embedded database. | [Quickstart](https://docs.gpustack.ai/latest/quickstart/) |
| SGLang | Needs an NVIDIA GPU. The first start downloads `SGLANG_MODEL` into the Hugging Face cache volume; set `HF_TOKEN` for gated models. Use `SGLANG_API_KEY` as a bearer token. | [Docs](https://docs.sglang.io/) |
| mistral.rs | No authentication. The first start downloads `MISTRALRS_MODEL` into the data volume. The chat UI is at `/ui` and the API at `/v1`. | [README](https://github.com/EricLBuehler/mistral.rs#readme) |
| Unsloth Studio | Needs an NVIDIA GPU with driver 570.26 or newer. Sign in as `unsloth` with `UNSLOTH_STUDIO_PASSWORD`; JupyterLab uses `UNSLOTH_JUPYTER_PASSWORD`. Notebooks, models and outputs stay in the workspace volume. | [Docker](https://unsloth.ai/docs/get-started/install/docker) |
| txtai | Send `TXTAI_API_TOKEN` as a bearer token; the container hashes it for txtai at start. Add documents with `/add`, build with `/index`, then query `/search`. The index stays in the data volume. | [API](https://neuml.github.io/txtai/api/) |
| SurfSense | AMD64 only. Sign in with `SURFSENSE_PASSWORD` and add model providers in the settings. The secret that encrypts provider keys is created in the data volume with the database and documents: back up the whole volume. | [README](https://github.com/MODSetter/SurfSense#readme) |
| Speakr | Sign in as `SPEAKR_ADMIN_USER`; registration is closed. Summaries use the text model (Ollama by default) and transcription an OpenAI-compatible speech-to-text endpoint. Recordings stay in the uploads volume and the database in the instance volume. | [Docs](https://murtaza-nasir.github.io/speakr/) |
| Presenton | Sign in as `PRESENTON_ADMIN_USER` and choose text and image providers in Settings. Keep `PRESENTON_URL` equal to the browser address. Turn the Community gallery off for offline use. Presentations and the database stay in the data volume. | [Docs](https://docs.presenton.ai/) |
| OpenChamber | Sign in with `OPENCHAMBER_UI_PASSWORD` and connect providers in the OpenCode settings. Projects go under `/home/openchamber/workspaces`. The first start prints the generated SSH public key in the log. | [README](https://github.com/openchamber/openchamber#readme) |
| Text Generation Web UI | AMD64 only. Sign in as `TEXTGEN_USER`; the API uses `TEXTGEN_API_KEY`. Keep both credentials to letters and digits, because the launcher passes them through a shell. Download and load a model on the Model tab. Models and chats stay in the user-data volume. | [Docker image](https://github.com/Atinoda/text-generation-webui-docker#readme) |
| Local Deep Research | Register your account; its password encrypts your database and cannot be recovered. Then set `LDR_ALLOW_REGISTRATIONS` to false. Web search uses the bundled SearXNG, which has no published port. | [README](https://github.com/LearningCircuit/local-deep-research#readme) |
| Sim | One-shot jobs prepare the uploads volume and run database migrations. Sign up, then set `SIM_REGISTRATION` to closed. Without an email provider Sim skips email verification and cannot send invitations or password resets. PostgreSQL with pgvector and Valkey are not published. | [Docker](https://docs.sim.ai/platform/self-hosting/docker) |

## Manual setup commands

Run these on the Docker host with the matching Compose project selected:

```sh
# LightRAG, Speakr and Local Deep Research defaults: models on the host's Ollama.
ollama pull qwen3:8b
ollama pull bge-m3

# LightRAG: count indexed documents by processing status through the API.
curl -H "X-API-Key: $LIGHTRAG_API_KEY" http://localhost:9621/documents/status_counts

# SGLang (port 30000) or text-generation-webui (port 5000): list the served model.
curl -H "Authorization: Bearer $SGLANG_API_KEY" http://localhost:30000/v1/models
curl -H "Authorization: Bearer $TEXTGEN_API_KEY" http://localhost:5000/v1/models

# txtai: index two documents and search them.
curl -X POST -H "Authorization: Bearer $TXTAI_API_TOKEN" -H "Content-Type: application/json" \
  -d '[{"id": "1", "text": "Dockyard deploys apps"}, {"id": "2", "text": "Ollama serves models"}]' \
  http://localhost:8000/add
curl -H "Authorization: Bearer $TXTAI_API_TOKEN" http://localhost:8000/index
curl -H "Authorization: Bearer $TXTAI_API_TOKEN" "http://localhost:8000/search?query=model+server"

# Unsloth Studio: reset the Studio password.
docker compose exec unsloth unsloth studio reset-password --username unsloth

# OpenChamber: show the generated SSH public key.
docker compose exec openchamber sh -c 'cat ~/.ssh/*.pub'
```

These templates create new deployments. They do not upgrade or migrate existing
application volumes.
