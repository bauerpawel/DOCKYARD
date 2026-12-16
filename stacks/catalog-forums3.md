# HumHub–Isso setup guide

These three entries add local Compose stacks for community discussion: the
HumHub social network with MariaDB, and the Remark42 and Isso comment servers
that websites embed with a script tag. Images are referenced by reviewed tags.
Remark42 and Isso provide AMD64 and ARM64 manifests; HumHub release images
before 1.20 are AMD64 only. Registry manifests, image configurations, official
website titles, logos and documentation links were checked on 2026-12-16. No
Docker engine was available during verification: checks cover the generated
feed, PHP MCP plans and the Docker Compose configuration parser. Installation,
sign-in and e-mail delivery were not tested.

Supply every required variable before deployment. Generate passwords, secrets
and salts with `openssl rand -hex 32`. The MariaDB root password is random and
not stored in the template. The HumHub database password applies only when the
volume is created; later changes to that variable have no effect.

HumHub creates its administrator in the web installer on the first visit. Open
it immediately after the first start: until the installer finishes, anyone who
reaches the port can run it.

Compose listeners bind to host loopback. Use an SSH tunnel for administration
and an HTTPS proxy on the Docker host to publish the network or a comment
server. Remark42 and Isso must be reachable from the browsers of your website's
visitors, at the public address given in the template.

| Application | First start and persistent data | Official reference |
| --- | --- | --- |
| HumHub | Finish the web installer at the published port; the database is already configured. Behind a proxy, `HUMHUB_TRUSTED_PROXIES` must include the address the proxy connects from. Marketplace modules stay in the data volume. The data and database volumes belong together. | [Docker image](https://github.com/humhub/docker#readme), [reverse proxy](https://docs.humhub.org/docs/admin/reverse-proxy) |
| Remark42 | E-mail sign-in needs a sender address and SMTP, or use GitHub sign-in. Sign in, copy your user ID from your profile panel in the widget, put it in `REMARK42_ADMIN_IDS` and redeploy. The data volume also holds the automatic backups. | [Installation](https://remark42.com/docs/getting-started/installation/), [parameters](https://remark42.com/docs/configuration/parameters/) |
| Isso | Comments are accepted only from `ISSO_WEBSITE_URL`. Moderate at `/admin` with `ISSO_ADMIN_PASSWORD`. Set `ISSO_TRUSTED_PROXY` behind a proxy, otherwise all visitors share one rate limit. The db volume holds the SQLite database. | [Installation](https://isso-comments.de/docs/reference/installation/), [server configuration](https://isso-comments.de/docs/reference/server-config/) |

Two forums were considered for this batch and left out. Discourse is installed
with its own launcher rather than a Compose file. Flarum publishes no official
image, and the maintained community image installs a fixed default
administrator.

## Manual setup commands

Run this on the Docker host with the matching Compose project selected:

```sh
# Gateway of the stack's network, the address a host proxy connects from
# (use it for ISSO_TRUSTED_PROXY; replace isso with humhub for HumHub).
docker inspect "$(docker compose ps -q isso)" \
  --format '{{range .NetworkSettings.Networks}}{{.Gateway}}{{end}}'
```

These templates create new deployments. They do not upgrade or migrate existing
application volumes.
