# Kong–Novu setup guide

These four entries add local Compose stacks for API back ends: the Kong and Tyk
API gateways, the Hasura GraphQL Engine and the Novu notification platform.
Images are referenced by reviewed tags and provide AMD64 and ARM64 manifests.
Registry manifests, image configurations, official website titles, logos and
documentation links were checked on 2026-12-16. No Docker engine was available
during verification: checks cover the generated feed, PHP MCP plans and the
Docker Compose configuration parser. Proxying, migrations and notification
delivery were not tested.

Supply every required variable before deployment. Generate passwords, secrets
and keys with `openssl rand -hex 32`, except the Novu credentials encryption
key, which must be exactly 32 characters (`openssl rand -hex 16`). Database
passwords apply only when the volumes are created; later changes to those
variables have no effect.

Every listener in this batch binds to host loopback. Kong's Admin API and Kong
Manager have no authentication in the open-source edition: anyone who reaches
those ports controls the gateway, so never publish them. Hasura and Tyk are
administered with the secret from the template. Novu has no built-in account:
the first person to sign up in the dashboard creates the organization, after
which `NOVU_DISABLE_REGISTRATION=true` closes sign-up.

| Application | First start and persistent data | Official reference |
| --- | --- | --- |
| Kong | A one-shot container bootstraps and upgrades the database schema before the gateway starts. Kong Manager needs both the Manager and the Admin API ports in the browser. Kong 3.9 uses PostgreSQL 16 here. Back up the database volume. | [Kong Gateway](https://developer.konghq.com/gateway/), [Docker image](https://github.com/Kong/docker-kong) |
| Hasura GraphQL Engine | Open `/console` with the admin secret. Connect the bundled database as a source through the `PG_DATABASE_URL` environment variable, or add your own databases. The database volume holds data and metadata. | [Docker deployment](https://hasura.io/docs/2.0/deployment/deployment-guides/docker/), [securing the endpoint](https://hasura.io/docs/2.0/deployment/securing-graphql-endpoint/) |
| Tyk Gateway | No web UI: manage APIs, policies and keys with the Gateway API and the `x-tyk-authorization` header. A one-shot container gives the non-root gateway ownership of the definition volumes. Back up the apps, policies and redis volumes. | [Tyk OSS gateway](https://tyk.io/docs/tyk-oss-gateway/), [Gateway API](https://tyk.io/docs/tyk-gateway-api/) |
| Novu | Sign up in the dashboard, then disable sign-up. The browser talks to the dashboard, the API and the WebSocket service, so all three addresses must be reachable. MongoDB 8 needs an x86-64 CPU with AVX or an ARMv8.2-A CPU. Back up the mongodb volume. | [Self-hosting](https://docs.novu.co/community/self-hosting-novu/overview), [Docker](https://docs.novu.co/community/self-hosting-novu/deploy-with-docker) |

Harbor was considered for this batch and left out: it is installed with its own
installer, which generates the Compose file and configuration.

## Manual setup commands

Run these on the Docker host:

```sh
# Kong Manager and the Admin API through one SSH tunnel (run on your computer).
ssh -L 8002:127.0.0.1:8002 -L 8001:127.0.0.1:8001 user@docker-host

# Novu dashboard, API and WebSocket service through one SSH tunnel.
ssh -L 4000:127.0.0.1:4000 -L 3000:127.0.0.1:3000 -L 3002:127.0.0.1:3002 user@docker-host

# Tyk: list API definitions with the Gateway API secret.
curl -H "x-tyk-authorization: $TYK_SECRET" http://localhost:8080/tyk/apis
```

These templates create new deployments. They do not upgrade or migrate existing
application volumes.
