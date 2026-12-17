# MikoPBX–LiveKit setup guide

These five entries add Compose stacks for telephony and voice on your own
server: the MikoPBX phone system, the Routr SIP server, the SIPCAPTURE Homer
capture server for troubleshooting calls, the TeamSpeak 3 voice chat server
and the LiveKit WebRTC media server. Images are referenced by reviewed tags and
provide AMD64 and ARM64 manifests, except TeamSpeak, which is AMD64 only.
Registry manifests, official website titles, logos and documentation links
were checked on 2026-12-17. No Docker engine was available during
verification: checks cover the generated feed, PHP MCP plans and the Docker
Compose configuration parser. Calls, registrations, captures and voice
connections were not tested.

None of these templates ships a fixed password. MikoPBX, Routr and LiveKit take
their passwords and keys from required variables. Homer and TeamSpeak generate
their first credentials and print them once in the container logs. Voice needs
ports that phones and clients can reach, so SIP, RTP, HEP and media ports are
published on every interface; web interfaces and management APIs are bound to
host loopback, except MikoPBX, which runs on the host network.

| Application | First start and persistent data | Official reference |
| --- | --- | --- |
| MikoPBX | Runs with host networking, as the project recommends, so it uses the host's ports directly: web 8080 and 8443, SSH 2223 with keys only, SIP 5060 and 5061, RTP 10000-10200, IAX 4569, AMI 5038, AJAM 8088 and 8089, and Redis, Beanstalk and NATS on loopback. Sign in as `admin` with `MIKOPBX_ADMIN_PASSWORD`. MikoPBX applies it at every start and then asks for a new password, which lasts until the next restart; change the variable to change it for good. Settings and recordings are in the cf and storage volumes. | [Docker Compose](https://docs.mikopbx.com/mikopbx/english/setup/docker/running-mikopbx-using-docker-compose) |
| Routr | An init job writes `routr.yaml` to the config volume when it is missing, the migrations job prepares PostgreSQL, and the server starts with SIP on port 5060 over UDP and TCP. `ROUTR_EXTERNAL_ADDRESS` must be the address phones use. There is no web interface: manage domains, agents, credentials, peers and trunks with `rctl` against the Data API on host loopback, using `ROUTR_API_KEY`. Use only letters and digits in `ROUTR_DB_PASSWORD`. | [README](https://github.com/fonoster/routr/blob/v3.1.4/README.md), [rctl](https://docs.routr.io/reference/rctl) |
| SIPCAPTURE Homer | Creates the `admin` user with a random password on the first start and prints it once as `bootstrap_password` in the logs; change it after signing in. HEP senders such as Asterisk's `res_hep` or heplify send to port 9060. Data is stored on the data volume only and deleted after `HOMER_RETENTION_DAYS`. The project sizes the container at about 8 GB of memory. | [Docker example](https://github.com/sipcapture/homer/blob/11.0.392/examples/docker/README.md), [retention](https://github.com/sipcapture/homer/blob/11.0.392/docs/RETENTION.md) |
| TeamSpeak 3 Server | Starts only when `TEAMSPEAK_LICENSE` is `accept`. The first start prints the serveradmin ServerQuery password and a privilege key once; keep both. Clients connect to UDP 9987 and use TCP 30033 for files; ServerQuery is on host loopback. Without a license file the server allows one virtual server with 32 slots. | [Official image](https://github.com/docker-library/docs/blob/master/teamspeak/README.md) |
| LiveKit Server | Reads one API key and secret from `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET` and announces `LIVEKIT_NODE_IP` for media, which uses UDP 7882 and TCP 7881. Signalling and the API are on host loopback port 7880; browsers need an HTTPS proxy with WebSocket support in front of it. No TURN server is configured. Nothing is stored. | [Deployment](https://docs.livekit.io/transport/self-hosting/deployment/), [ports](https://docs.livekit.io/transport/self-hosting/ports-firewall/) |

Six other candidates were left out:

- Asterisk, FreePBX: no official Docker image; Asterisk with a web interface
  is covered by MikoPBX.
- FreeSWITCH: the official Dockerfiles are based on Debian 8, and the only
  published image, `signalwire/freeswitch-public-base`, was last updated in
  June 2024.
- Kamailio: the sample configuration that ships with it accepts registrations
  without a password; authentication needs a database and a configuration of
  your own.
- OpenSIPS: its default configuration also has no authentication and relays
  calls to other domains for any caller with a local From address.
- Flexisip: the image is built from source only.

## Manual setup commands

Run these on the Docker host:

```sh
# Passwords and keys for MikoPBX, Routr and LiveKit.
openssl rand -base64 24
openssl rand -hex 32

# Routr: install rctl, then create a domain through the Data API.
npm install -g @routr/ctl
export ROUTR_API_KEY=YOUR_KEY
rctl domains create --insecure

# Homer and TeamSpeak: read the credentials printed on the first start.
docker logs CONTAINER 2>&1 | grep bootstrap_password
docker logs CONTAINER 2>&1 | grep -i -E 'password|token'

# TeamSpeak: read the license before accepting it.
docker run --rm -e TS3SERVER_LICENSE=view teamspeak:3.13.9
```

These templates create new deployments. They do not upgrade or migrate existing
application volumes.
