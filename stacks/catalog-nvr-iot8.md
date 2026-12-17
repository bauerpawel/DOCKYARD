# Viseron–TasmoAdmin setup guide

These five entries add Compose stacks for watching cameras and running smart
home and IoT devices on your own server: the Viseron and Kerberos Agent video
recorders, the OpenRemote IoT platform, the FHEM home automation server and
the TasmoAdmin panel for Tasmota devices. Images are referenced by reviewed
tags and provide AMD64 and ARM64 manifests. Registry manifests, official
website titles, logos and documentation links were checked on 2026-12-17. No
Docker engine was available during verification: checks cover the generated
feed, PHP MCP plans and the Docker Compose configuration parser. Camera
recording, device control and the first logins were not tested.

None of these templates ships a fixed password. Viseron and TasmoAdmin create
the first account on the first visit, so open them right after deploying.
Kerberos Agent and OpenRemote take their passwords from required variables.
FHEM has no login until you add one. Every web port except OpenRemote's is
bound to host loopback; put an HTTPS proxy with access control in front of a
port before publishing it.

| Application | First start and persistent data | Official reference |
| --- | --- | --- |
| Viseron | A one-shot init job writes `config.yaml` with `webserver: auth:` when the config volume has none, so the first visit opens the onboarding page that creates the admin account. Add cameras, detectors and the `nvr` component in Settings > Configuration. The config volume also holds the internal PostgreSQL database; recordings, snapshots, thumbnails, event clips and timelapses have their own volumes. | [Installation](https://viseron.netlify.app/docs/documentation/installation), [authentication](https://viseron.netlify.app/docs/documentation/configuration/authentication) |
| Kerberos Agent | Serves one camera. The only account comes from `KERBEROS_USERNAME` and `KERBEROS_PASSWORD` at every start; the token signing key is generated on first start and kept in the config volume. Enter the RTSP address and the time zone in the settings. Set a maximum size for the recordings volume, or recordings may fill the disk. | [README](https://github.com/kerberos-io/agent/blob/v3.16.1/README.md), [documentation](https://doc.kerberos.io/agent/) |
| OpenRemote | The proxy publishes ports 80, 443 and 8883 on all interfaces. `OPENREMOTE_HOSTNAME` must be the address you open: an IP address or a name without a dot gets a self-signed certificate, and a public domain name gets a Let's Encrypt certificate. Sign in as `admin` with `OPENREMOTE_ADMIN_PASSWORD`. The admin and database passwords are stored when the volumes are created. | [Quick start](https://docs.openremote.io/docs/quick-start), [proxy](https://github.com/openremote/proxy/blob/3.2.19.0/README.md) |
| FHEM | Starts with the default `fhem.cfg` in the data volume. FHEMWEB has no password and runs any command entered in it; add one with the `allowed` module before publishing the port. | [Docker image](https://github.com/fhem/fhem-docker/blob/v5.6.1/README.md), [command reference](https://fhem.de/commandref.html) |
| TasmoAdmin | The first visit sets the login. Devices are added by IP address, network scan or MQTT discovery. Device passwords are encrypted with a key generated in the data volume, so back up the whole volume. | [README](https://github.com/TasmoAdmin/TasmoAdmin/blob/v5.1.2/README.md) |

Five other candidates were left out because they start with a fixed account:

- ZoneMinder 1.38: the login is off by default and, once turned on, accepts
  `admin`/`admin`; only the 1.39 development builds ask for a password at
  first login.
- motionEye: the `admin` account has an empty password.
- Shinobi: the superuser is `admin@shinobi.video` with the password `admin`,
  from `super.sample.json`.
- ThingsBoard: creates `sysadmin@thingsboard.org`/`sysadmin` and
  `tenant@thingsboard.org`/`tenant`.
- ChirpStack: its first database migration creates an `admin` account with a
  fixed password.

## Manual setup commands

Run these on the Docker host:

```sh
# Kerberos Agent and OpenRemote passwords.
openssl rand -base64 24
openssl rand -hex 32
```

Protect FHEMWEB by entering these lines one by one in its command field:

```text
define allowedWEB allowed
attr allowedWEB validFor WEB
set allowedWEB basicAuth USER PASSWORD
save
```

Replace `USER` and `PASSWORD` with the login you want.

These templates create new deployments. They do not upgrade or migrate existing
application volumes.
