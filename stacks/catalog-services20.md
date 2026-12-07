# Gluetun–Part-DB setup guide

These twenty entries add four container templates and sixteen local Compose
stacks. All application and companion images are pinned to reviewed SHA-256
digests and provide AMD64 and ARM64 manifests. Registry manifests, official
website titles, logos and documentation links were checked on 2026-12-07. No
Docker engine was available during verification: checks cover the generated
feed, PHP MCP plans, the Docker Compose configuration parser and parsing of the
inline configuration files. Running services were not tested. The Pelican Panel
image is a 1.0 release candidate.

Supply every required variable before deployment. Generate separate secrets with
`openssl rand -hex 32` and keep them with backups; hexadecimal values stay valid
inside connection URLs and configuration files. Values stored during first
initialization do not change when an environment variable is edited later. The
coturn and go2rtc stacks use inline configurations, which need Compose 2.23.1 or
newer. Run `docker compose config` before starting a stack.

Compose web listeners bind to host loopback. Use an SSH tunnel or an HTTPS proxy
on the Docker host for remote access. These protocol ports are published on all
interfaces: coturn (TCP/UDP 3478, UDP 49160-49200), Warpgate SSH, Graylog syslog
and GELF, AzuraCast station ports (TCP 8000-8049) and go2rtc RTSP and WebRTC.
Single-container templates use Portainer's port mapping controls. Gluetun
(`NET_ADMIN` and `/dev/net/tun`) and PiGallery2 (host photo directory) require
separate MCP host-access approval.

| Application | First start and persistent data | Official reference |
| --- | --- | --- |
| Gluetun | Set the provider and either the WireGuard key and address or the OpenVPN credentials; leave the unused pair empty. The HTTP proxy on local port 8888 requires its password. Attach other containers with `network_mode: container:NAME` and publish their ports on Gluetun. The control server is not published. | [Wiki](https://github.com/qdm12/gluetun-wiki) |
| coturn | Set the realm, the host's public IPv4 address and the shared secret, then forward TCP/UDP 3478 and UDP 49160-49200. Applications derive time-limited credentials from the secret. Relaying to private, loopback and link-local networks is refused. TLS is off. No data volume. | [Docker](https://github.com/coturn/coturn/blob/master/docker/coturn/README.md) |
| Warpgate | A one-shot job creates the configuration and the `admin` account, and skips an existing configuration. The portal uses HTTPS with a self-signed certificate on local port 8443. Session recordings are kept in the data volume. | [Documentation](https://warpgate.null.page/) |
| Graylog | Set `vm.max_map_count` on the host first (command below). Sign in to the preflight setup with the one-time login from the server log, provision the Data Node certificates, then sign in as `admin`. Create inputs before sending logs to the syslog and GELF ports. Allow at least 4 GB of RAM. | [Docker](https://go2docs.graylog.org/current/downloading_and_installing_graylog/docker_installation.htm) |
| Kener | `KENER_ORIGIN` must match the browser address exactly. Create the first administrator at `/account/signin` right after the first start. SQLite stays in the data volume; Valkey holds queues. | [Documentation](https://kener.ing/docs) |
| Psono | A one-shot job generates server keys, applies migrations and creates the administrator `PSONO_ADMIN_NAME@PSONO_USER_DOMAIN`. Back up `settings.yaml` in the config volume with the database: without the keys the stored data is unreadable. Registration and password recovery are off until SMTP is configured. | [Combo image](https://doc.psono.com/admin/installation/install-psono-ce.html) |
| Langfuse | The first start creates the organization, the Default project and the administrator; sign-up is disabled. `LANGFUSE_ENCRYPTION_KEY` must be 64 hex characters. Media uploads and batch exports are off. Keep the PostgreSQL, ClickHouse, Valkey and object storage volumes. Allow at least 4 GB of RAM. | [Docker Compose](https://langfuse.com/self-hosting/deployment/docker-compose) |
| Kroki | No authentication; keep the API private. Secure mode blocks includes. Only the Mermaid companion is included; BPMN, Excalidraw and diagrams.net need extra companion containers. No data volume. | [Documentation](https://docs.kroki.io/kroki/) |
| Vane | No login: anyone who reaches the port can use the configured model providers and read the history. Enter providers and API keys in the setup screen. Settings, chats and uploads stay in the data volume. | [README](https://github.com/ItzCrazyKns/Vane#readme) |
| Label Studio | The first account comes from the template; sign-up requires an invitation link. Set `LABEL_STUDIO_HOST` behind a proxy. SQLite and uploads stay in `/label-studio/data`, owned by UID 1001. | [Start](https://labelstud.io/guide/start) |
| RStudio Server | Sign in as `rstudio`. Packages installed by the user persist in `/home/rstudio`. Use an HTTPS proxy that forwards WebSockets. | [Rocker](https://rocker-project.org/images/versioned/rstudio.html) |
| AzuraCast | The setup wizard creates the administrator and the first station. Keep `MYSQL_PASSWORD` unchanged. Stations take ports from 8000-8049. The updater and SFTP are not included; update by changing the image and use the backup page first. | [Documentation](https://www.azuracast.com/docs/) |
| go2rtc | Set `GO2RTC_WEBRTC_CANDIDATE` to the host's LAN address with port 8555 for WebRTC through Docker NAT. Streams added in the web editor are saved in `/config/go2rtc.yaml`; credentials and the candidate come from the template file and override it. | [README](https://github.com/AlexxIT/go2rtc#readme) |
| PiGallery2 | **Default login `admin`/`admin`; change it immediately.** Photos are mounted read-only from `PIGALLERY2_PHOTOS_DIR`, which must exist. Keep the config, database and thumbnail volumes. | [Docker](https://github.com/bpatrik/pigallery2/blob/master/docker/README.md) |
| Pelican Panel | Complete `/installer` right after the first start; SQLite, file cache and database queue are the defaults. Install Wings separately on every game host. The generated `APP_KEY` and database stay in the data volume. | [Installation](https://pelican.dev/docs/panel/install/) |
| Akaunting | A one-shot job installs the application and creates the company and administrator; it skips an existing installation. Configure mail in Settings. Keep the data and database volumes. | [Docker](https://github.com/akaunting/docker#readme) |
| ezBookkeeping | Register your accounts, then set `EBK_USER_ENABLE_REGISTER=false` and recreate the container. Keep `EBK_SECURITY_SECRET_KEY`. Data and storage volumes are owned by UID 1000. | [Installation](https://ezbookkeeping.mayswind.net/installation/) |
| Tuwunel | `TUWUNEL_SERVER_NAME` is permanent. Route `/_matrix/` and `/.well-known/matrix/` to local port 8008. Register the first account with the token; it becomes the administrator. Then turn registration off. | [Docker](https://matrix-construct.github.io/tuwunel/deploying/docker.html) |
| HortusFox | The first start creates the administrator from the template. Use a hexadecimal password: the image inserts it into SQL and PHP strings. Photos, attachments, backups, themes and logs have separate volumes. | [Docker](https://github.com/danielbrendel/hortusfox-web#docker) |
| Part-DB | `BASE_CURRENCY` cannot change later. The initial `admin` password is printed in the log during the first migration (command below). Migrations back up SQLite first. Downloads of attachments from URLs are off. | [Docker](https://docs.part-db.de/installation/installation_docker.html) |

## Manual setup commands

Run these on the Docker host with the matching Compose project or container selected:

```sh
# Graylog: required by the Data Node's OpenSearch; also add it to /etc/sysctl.conf.
sudo sysctl -w vm.max_map_count=262144

# Graylog: value for GRAYLOG_ROOT_PASSWORD_SHA2.
echo -n 'ADMIN_PASSWORD' | sha256sum | cut -d ' ' -f 1

# Graylog: one-time preflight login.
docker compose logs graylog | grep -i -A 3 'initial configuration'

# Psono: create another user.
docker compose exec psono python3 /root/psono/manage.py createuser USER@DOMAIN PASSWORD EMAIL

# Part-DB: initial admin password, or set a new one.
docker logs CONTAINER 2>&1 | grep -i password
docker exec --user=www-data CONTAINER php bin/console partdb:users:set-password admin
```

These templates create new deployments. They do not upgrade or migrate existing
application volumes.
