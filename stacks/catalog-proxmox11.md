# PVEPilot–PVE Panel setup guide

These eleven entries add local Compose stacks for Proxmox VE and Proxmox Backup
Server: an MCP server for AI agents, two multi-cluster management interfaces,
Proxmox Datacenter Manager and Proxmox Backup Server in community containers, a
backup client, a Prometheus exporter, a load balancer, two self-service portals
and a homelab map that imports Proxmox inventory. All application and companion
images are referenced by reviewed tags. The ProxCenter image provides AMD64
manifests only; every other image provides AMD64 and ARM64 manifests. The
Proxmox Backup Client image publishes only dated tags per architecture, so its
template uses the multi-architecture `latest` tag. Registry manifests, image
configurations, official website titles, logos and documentation links were
checked on 2026-12-16. No Docker engine or Proxmox cluster was available during
verification: checks cover the generated feed, PHP MCP plans, the Docker Compose
configuration parser and parsing of the inline ProxLB configuration. Running
services, Proxmox API calls, migrations and backups were not tested.

Proxmox Datacenter Manager and Proxmox Backup Server run here in containers by
dockur. Proxmox Server Solutions does not publish them, and the supported
installation of both products is the ISO or the Debian packages. The Datacenter
Manager container refuses to start without privileged mode.

Supply every required variable before deployment. Generate separate secrets with
`openssl rand -hex 32` and keep them with backups; hexadecimal values stay valid
inside connection URLs. ProxCenter encrypts stored Proxmox credentials with
`PROXCENTER_APP_SECRET`, so keep it with the database backup. Database passwords
apply when the database volume is created. The Datacenter Manager and Backup
Server root passwords apply at every start. The PVE Panel administrator is
created only while no account exists. The PVMSS admin value and the Homelable
password are bcrypt hashes: in Portainer and MCP environment inputs use ordinary
dollar signs, and double them only when writing the hash directly into Compose
YAML. The ProxLB configuration is inline, which needs Compose 2.23.1 or newer.
Run `docker compose config` before starting a stack.

Give each application its own Proxmox user and API token, with only the rights
its note lists. Proxmox VE privilege-separated tokens need their own ACL
entries; tokens created with `--privsep 0` inherit the user's rights. On Proxmox
Backup Server a token gets only the roles held by both itself and its user, so
grant the role to both.

Compose listeners bind to host loopback. Use an SSH tunnel or an HTTPS proxy on
the Docker host for remote access. Proxmox Backup Server publishes port 8007 on
all interfaces, because Proxmox VE nodes and backup clients connect to it, and
it accepts root logins: allow the port only from those hosts. The PBS exporter
listens on loopback until `PBS_EXPORTER_BIND_IP` is set to a LAN address for a
remote Prometheus; its metrics have no authentication. ProxCenter and PegaProx
answer anyone who reaches them until the first administrator is created. Proxmox
Datacenter Manager (privileged mode) and the Proxmox Backup Client (host
directory bind) require separate MCP host-access approval.

| Application | First start and persistent data | Official reference |
| --- | --- | --- |
| PVEPilot | Create a read-only user and token with `PVEAuditor` on `/`. Connect MCP clients to `http://localhost:8000/mcp` with `Authorization: Bearer PVEPILOT_AUTH_TOKEN`. Write tools need `PVEPILOT_ENABLE_WRITE=true` and a second token with `VM.PowerMgmt` and `VM.Snapshot` on `/vms`. Put a self-signed cluster CA into the ca volume. Nothing else is stored. | [README](https://github.com/bauerpawel/pvepilot#readme) |
| ProxCenter | Create the first administrator at once, then add clusters and backup servers with API tokens. Community Edition only. The data volume and PostgreSQL hold settings, encrypted credentials and metrics history. | [Docs](https://docs.proxcenter.io/) |
| PegaProx | The first visit to `https://localhost:5000` runs the setup wizard that creates the administrator. Clusters are added with an address and credentials. The config volume holds the encrypted database, its key and certificates. | [README](https://github.com/PegaProx/project-pegaprox#readme) |
| Proxmox Datacenter Manager | Sign in at `https://localhost:8443` as `root` (Linux PAM) with `PDM_ROOT_PASSWORD`. Add each cluster or backup server under Remotes with its fingerprint. The config and data volumes hold remotes and metrics. | [Docs](https://pdm.proxmox.com/docs/) |
| Proxmox Backup Server | Sign in at `https://HOST:8007` as `root` (Linux PAM) with `PBS_ROOT_PASSWORD`. The first start creates the datastore `data` in the data volume. Copy the fingerprint and add the server to Proxmox VE as storage. | [Docs](https://pbs.proxmox.com/docs/) |
| Proxmox Backup Client | Deploy once without `PBS_CLIENT_ENCRYPTION_PASSWORD`, copy the password printed in the first log, set it and redeploy. Back up `encryption-key.json` from the config volume with its password outside this host. The source directory must exist; it is mounted read-only. | [README](https://github.com/Aterfax/pbs-client-docker#readme) |
| Proxmox Backup Server Exporter | Create a user and token with `Audit` on `/` for both. Scrape `/metrics` on port 10019. Nothing is stored. | [README](https://github.com/natrontech/pbs-exporter#readme) |
| ProxLB | Create the `proxlb` role and a token with `--privsep 0`. It starts with migrations off: read the log for a few runs, then set `PROXLB_MIGRATE=true`. Run one instance per cluster. Nothing is stored. | [Configuration](https://github.com/credativ/ProxLB/blob/main/docs/03_configuration.md) |
| PVMSS | Create the roles, service user and token from the README. Turn on Local administrator and sign in as `admin`, then approve resources and create self-service users. The data volume holds the SQLite database. | [README](https://github.com/julienhmmt/pvmss#readme) |
| Homelable | Sign in with `HOMELABLE_USERNAME` and the password behind `HOMELABLE_PASSWORD_HASH`. Import Proxmox with a read-only `PVEAuditor` token in the Proxmox Import dialog, or set the `HOMELABLE_PROXMOX_*` variables and turn on auto-sync. Scans from the Docker bridge find hosts but not MAC addresses. The data volume holds the SQLite database and uploads. | [Proxmox import](https://github.com/Pouzor/homelable/blob/main/docs/proxmox-import.md) |
| PVE Panel | Create the `PanelCustomer` role, the `customers` pool and a token with `--privsep 0`. Sign in to the admin portal on port 3001 and run its Setup check. Publish only the customer portal on port 3000. The data volume holds the SQLite database. | [Docs](https://sebastianflint.github.io/pve-panel/) |

## Manual setup commands

Run the `pveum` commands on a Proxmox VE node and the `proxmox-backup-manager`
commands on the backup server. Run the `docker` commands on the Docker host with
the matching Compose project selected:

```sh
# PVEPilot: read-only user and privilege-separated token.
pveum user add mcp@pve
pveum acl modify / --users mcp@pve --roles PVEAuditor
pveum user token add mcp@pve mcp-readonly --privsep 1
pveum acl modify / --tokens 'mcp@pve!mcp-readonly' --roles PVEAuditor

# PVEPilot and PVE Panel: copy the cluster CA into the ca volume
# (PROJECT is the Compose project name).
scp root@pve.example.com:/etc/pve/pve-root-ca.pem .
docker run --rm -v PROJECT_ca:/ca -v "$PWD":/in:ro busybox:1.37.0 cp /in/pve-root-ca.pem /ca/

# ProxLB: role, user and token that inherits the user's rights.
pveum role add proxlb --privs Datastore.Audit,Sys.Audit,VM.Audit,VM.Migrate
pveum user add proxlb@pve
pveum acl modify / --roles proxlb --users proxlb@pve
pveum user token add proxlb@pve proxlb --privsep 0

# PVE Panel: customer pool, role and token.
pveum user add panel@pve
pveum role add PanelCustomer --privs "VM.Audit VM.PowerMgmt VM.Console VM.Snapshot VM.Snapshot.Rollback VM.GuestAgent.Audit"
pveum pool add customers
pveum acl modify /pool/customers --users panel@pve --roles PanelCustomer
pveum user token add panel@pve panel --privsep 0

# PBS exporter: read-only user and token on the backup server.
proxmox-backup-manager user create exporter@pbs
proxmox-backup-manager user generate-token exporter@pbs pbs-exporter
proxmox-backup-manager acl update / Audit --auth-id exporter@pbs
proxmox-backup-manager acl update / Audit --auth-id 'exporter@pbs!pbs-exporter'

# PVMSS: bcrypt hash for the local admin account.
htpasswd -bnBC 10 "" 'PASSWORD' | tr -d ':\n'

# Homelable: bcrypt hash for the web UI login.
docker run --rm ghcr.io/pouzor/homelable-backend:3.8.0 \
  python -c 'import bcrypt; print(bcrypt.hashpw(b"PASSWORD", bcrypt.gensalt()).decode())'

# Proxmox Backup Client: start a backup now and list the backups.
docker compose exec pbs-client backupnow
docker compose exec pbs-client list-all-backups
```

These templates create new deployments. They do not upgrade or migrate existing
application volumes.
