# PrestaShop–EverShop setup guide

These two entries add local Compose stacks for complete online shops with a
storefront and an administration panel: PrestaShop with MySQL and EverShop with
PostgreSQL. All application and companion images are referenced by reviewed
tags and provide AMD64 and ARM64 manifests. Registry manifests, image
configurations, official website titles, logos and documentation links were
checked on 2026-12-16. No Docker engine was available during verification:
checks cover the generated feed, PHP MCP plans and the Docker Compose
configuration parser. Installation, checkout and payments were not tested.

Supply every required variable before deployment. Generate database passwords
with `openssl rand -hex 32`; PrestaShop passes its database password to the
installer on a command line, so hexadecimal values avoid quoting problems. The
MySQL root password is random and not stored in the template. Database
passwords and the PrestaShop administrator apply only when the volumes are
created; later changes to those variables have no effect.

PrestaShop stores its domain in the database during installation. Set
`PRESTASHOP_DOMAIN` to the host and port customers will use before the first
start, and keep `PRESTASHOP_ADMIN_DIR` hard to guess: it is the path of the
back office. EverShop has no administrator until one is created with its
`user:create` command; until then nobody can sign in to the admin panel.

Compose listeners bind to host loopback. Use an SSH tunnel for administration
and an HTTPS proxy on the Docker host to publish a shop. Configure outgoing
e-mail and payment methods in each shop before taking orders.

| Application | First start and persistent data | Official reference |
| --- | --- | --- |
| PrestaShop | The first start installs the shop into the data volume, which takes a few minutes, with the administrator from `PRESTASHOP_ADMIN_EMAIL` and `PRESTASHOP_ADMIN_PASSWORD`. The back office is at `/PRESTASHOP_ADMIN_DIR`. Set `PRESTASHOP_ENABLE_SSL=1` before installation for a shop behind an HTTPS proxy. The data and database volumes belong together. | [Installation](https://devdocs.prestashop-project.org/9/basics/installation/) |
| EverShop | Database migrations run at every start. Create the administrator with the command below, then sign in at `/admin`. Uploaded images stay in the media volume. | [Installation guide](https://evershop.io/docs/development/getting-started/installation-guide) |

Saleor was considered for this batch and left out: it is headless, and its
storefront is not published as an image.

## Manual setup commands

Run these on the Docker host with the matching Compose project selected:

```sh
# EverShop: create the administrator (password of at least 8 characters).
docker compose exec evershop npm run user:create -- --name "Admin" \
  --email "admin@example.com" --password "PASSWORD"

# EverShop: change that administrator's password later.
docker compose exec evershop npm run user:changePassword -- \
  --email "admin@example.com" --password "NEW-PASSWORD"
```

These templates create new deployments. They do not upgrade or migrate existing
application volumes.
