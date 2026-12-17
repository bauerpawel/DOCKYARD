# BunkerWeb–Anubis setup guide

These two entries add Compose stacks that protect web services: the BunkerWeb
web application firewall, a reverse proxy with a web UI, and the Anubis bot
filter that sits between an existing reverse proxy and one website. Images are
referenced by reviewed tags and provide AMD64 and ARM64 manifests. Registry
manifests, image configurations, official website titles, logos and
documentation links were checked on 2026-12-16. No Docker engine was available
during verification: checks cover the generated feed, PHP MCP plans and the
Docker Compose configuration parser. Traffic filtering, certificates and
challenges were not tested.

Supply every required variable before deployment. Generate passwords, tokens
and keys with `openssl rand -hex 32`. The BunkerWeb administrator password must
also contain an uppercase letter, a lowercase letter, a digit and one of
`#@?!$%^&*-`, for example the output of `openssl rand -hex 16` followed by
`Aa1-`. A password that does not meet the policy creates no account, and the
UI then shows its setup wizard on the loopback port. The database password
applies only when the volume is created.

BunkerWeb is the only listener in this batch on all host interfaces: its proxy
publishes HTTP and HTTPS, by default on ports 80 and 443, because it must
receive public traffic. Its web UI, database and Valkey stay private, and the
UI is not exposed through the proxy. Anubis binds to host loopback; point the
reverse proxy that already serves your website at it.

| Application | First start and persistent data | Official reference |
| --- | --- | --- |
| BunkerWeb | Open the UI at the loopback port and sign in with the template's administrator. Add each website under Services with its domain and upstream: `http://host.docker.internal:PORT` for an app published on the Docker host, or a container attached to this stack's `bw-services` network. Point DNS to the host and enable Let's Encrypt per service. `BUNKERWEB_API_SUBNET` must not overlap other networks. Back up the database volume. | [Quickstart](https://docs.bunkerweb.io/1.6.20/quickstart-guide/), [web UI](https://docs.bunkerweb.io/1.6.20/web-ui/) |
| Anubis | `ANUBIS_TARGET` is the protected website. Keep `ANUBIS_PRIVATE_KEY` stable so challenge cookies survive restarts. The reverse proxy must send `Host` and `X-Real-IP`. Run one stack per protected website; it keeps no data. | [Installation](https://anubis.techaro.lol/docs/admin/installation), [Docker Compose](https://anubis.techaro.lol/docs/admin/environments/docker-compose) |

SafeLine was considered for this batch and left out: its management container
mounts the host's `/var/run`, which holds the Docker socket, and its proxy runs
in the host network with fixed addresses.

## Manual setup commands

Run these on the Docker host with the matching Compose project selected:

```sh
# BunkerWeb: an administrator password that meets the policy.
echo "$(openssl rand -hex 16)Aa1-"

# Anubis: example nginx location for the protected site.
#   location / {
#     proxy_set_header Host $host;
#     proxy_set_header X-Real-IP $remote_addr;
#     proxy_pass http://127.0.0.1:8923;
#   }
```

These templates create new deployments. They do not upgrade or migrate existing
application volumes.
