# Redash–Airflow setup guide

These four entries add local Compose stacks for working with data: the Redash
query and dashboard tool, the Mathesar spreadsheet interface for PostgreSQL, the
Datasette explorer for SQLite files and the Apache Airflow workflow scheduler.
Images are referenced by reviewed tags. They provide AMD64 and ARM64
manifests, except Datasette, whose official image is AMD64 only. Registry
manifests, official website titles, logos and documentation links were checked
on 2026-12-16. No Docker engine was available during verification: checks
cover the generated feed, PHP MCP plans and the Docker Compose configuration
parser. Queries, imports and DAG runs were not tested.

Supply every required variable before deployment. Generate passwords, secrets
and keys with `openssl rand -hex 32`, except the Airflow Fernet key, which must
be URL-safe base64 of 32 bytes (`openssl rand -base64 32 | tr '+/' '-_'`).
Database passwords apply only when the volumes are created; later changes to
those variables have no effect. Keep the Redash data source key, the Mathesar
secret key and the Airflow Fernet key: they encrypt saved credentials.

Every listener in this batch binds to host loopback. Redash and Mathesar have no
default account: the first person to open them creates the administrator, so
open them right after deployment. Airflow creates its administrator from the
template variables. Datasette has no login at all and serves every database in
its volume to anyone who reaches the port.

| Application | First start and persistent data | Official reference |
| --- | --- | --- |
| Redash | A one-shot container creates the schema on an empty database and applies migrations after upgrades. Create the administrator and organization on the setup page, then add data sources with read-only accounts. Without e-mail settings, invitation links are shown to the administrator. Back up the database volume. | [Setup](https://redash.io/help/open-source/setup/), [setup repository](https://github.com/getredash/setup) |
| Mathesar | Create the administrator on the first page; usage statistics are opt-in. Create databases on the bundled server (host `db`) or connect existing PostgreSQL 14–18 servers. Add other host names to `MATHESAR_ALLOWED_HOSTS`. Back up the database and media volumes. | [Docker Compose install](https://docs.mathesar.org/latest/administration/install-via-docker-compose/), [environment variables](https://docs.mathesar.org/latest/configuration/env-variables/) |
| Datasette | Copy SQLite files and an optional `metadata.yml` into the data volume, then restart. Queries are read-only. Back up the data volume. | [Installation](https://docs.datasette.io/en/stable/installation.html), [metadata](https://docs.datasette.io/en/stable/metadata.html) |
| Apache Airflow | A one-shot root container hands the shared volumes to the image's `airflow` user, migrates the database and creates the administrator. The LocalExecutor runs tasks in the scheduler container; extra Python packages need a custom image. Needs at least 4 GB of RAM. Back up the database and dags volumes. | [Docker Compose](https://airflow.apache.org/docs/apache-airflow/3.4.1/howto/docker-compose/index.html), [Fernet key](https://airflow.apache.org/docs/apache-airflow/3.4.1/security/secrets/fernet.html) |

Apache Superset was considered for this batch and left out: its official
`lean` image ships without database drivers, including the driver for its own
metadata database, and the project asks deployments to build their own image.

## Manual setup commands

Run these on the Docker host:

```sh
# Airflow Fernet key: URL-safe base64 of 32 random bytes.
openssl rand -base64 32 | tr '+/' '-_'

# Datasette: copy a database into the data volume and reload.
docker cp mydata.db CONTAINER:/data/
docker restart CONTAINER

# Airflow: add a DAG file; the DAG processor picks it up.
docker cp my_dag.py CONTAINER:/opt/airflow/dags/
```

Replace `CONTAINER` with the Datasette container or any Airflow container that
mounts the dags volume, as listed by `docker ps`.

These templates create new deployments. They do not upgrade or migrate existing
application volumes.
