# OSRM–Martin setup guide

These five entries add Compose stacks for running maps, routing and weather
services on your own server: the OSRM and Valhalla routing engines, the
Open-Meteo weather API, and the TileServer GL and Martin map tile servers.
Images are referenced by reviewed tags and provide AMD64 and ARM64 manifests,
except the PostGIS image bundled with Martin, which is AMD64 only. Registry
manifests, official website titles, logos and documentation links were checked
on 2026-12-16. No Docker engine was available during verification: checks
cover the generated feed, PHP MCP plans and the Docker Compose configuration
parser. Graph builds, tile rendering and weather queries were not tested.

Every stack binds its ports to host loopback and has no login. Put an HTTPS
proxy with access control in front of a port before publishing it. OpenStreetMap
data is licensed under the ODbL and Open-Meteo weather data under CC BY 4.0;
both require attribution in the applications that show them.

The routing engines download an OpenStreetMap extract in `.osm.pbf` format, for
example from [Geofabrik](https://download.geofabrik.de/), and build their
graphs from it at first start. Start with a small region: a large country can
take hours and many gigabytes of memory.

| Application | First start and persistent data | Official reference |
| --- | --- | --- |
| OSRM | The download job fetches `OSRM_PBF_URL` and the prepare job runs `osrm-extract`, `osrm-partition` and `osrm-customize` for the chosen profile; the API starts when both finish. A new URL or profile rebuilds the graph at the next deploy. Everything lives in the data volume. | [Docker usage](https://github.com/Project-OSRM/osrm-backend/blob/v26.11.0/README.md#using-docker), [HTTP API](https://github.com/Project-OSRM/osrm-backend/blob/v26.11.0/docs/http.md) |
| Valhalla | The scripted image downloads `VALHALLA_PBF_URL` when the volume has no extract, builds the tiles with the admin and time zone databases, then serves them; later restarts reuse the tiles. Settings are in `valhalla.json` in the custom_files volume. To switch regions, remove the volume. | [Docker image](https://github.com/valhalla/valhalla/blob/3.9.3/docker/README.md), [API reference](https://valhalla.github.io/valhalla/api/turn-by-turn/api-reference/) |
| Open-Meteo | Reads forecasts from the Open-Meteo open-data distribution on AWS and caches them in the data volume, up to `OPEN_METEO_CACHE_SIZE`. On x86-64 it needs a Skylake-level processor with AVX2. | [Getting started](https://github.com/open-meteo/open-meteo/blob/1.9.0/docs/getting-started.md), [remote data](https://github.com/open-meteo/open-meteo/blob/1.9.0/docs/remote-data.md) |
| TileServer GL | With an empty data volume it downloads a small Zurich sample. Copy your `.mbtiles` or `.pmtiles` file, or a `config.json` with styles and fonts, into the volume and restart. | [Deployment](https://tileserver.readthedocs.io/en/latest/deployment.html), [configuration](https://tileserver.readthedocs.io/en/latest/config.html) |
| Martin | Publishes PostGIS tables, views and tile functions found at start, and `.mbtiles` and `.pmtiles` files in the files volume. The PostGIS port is bound to host loopback for loading data. Use only letters and digits in `MARTIN_DB_PASSWORD`, which is part of the connection URL. Back up the database volume. | [Docker Compose](https://maplibre.org/martin/run-with-docker-compose/), [PostGIS tables](https://maplibre.org/martin/sources-pg-tables/) |

Two other candidates were left out:

- Nominatim: the project publishes no Docker image, and its installation guide
  says it has not tested the community image and cannot support it.
- GraphHopper: the project publishes no Docker image; its README points to a
  community image built daily from the development branch.

## Manual setup commands

Run these on the Docker host:

```sh
# Martin database password: letters and digits only.
openssl rand -hex 32

# Load a GeoJSON file into the Martin database, then restart Martin.
ogr2ogr -f PostgreSQL "PG:host=127.0.0.1 port=5432 dbname=martin user=martin password=PASSWORD" roads.geojson
docker restart CONTAINER

# Replace the TileServer GL sample with your own file, then restart.
docker cp map.pmtiles CONTAINER:/data/
docker exec CONTAINER rm /data/zurich_switzerland.mbtiles
docker restart CONTAINER

# Add a tile file to Martin, then restart.
docker cp map.pmtiles CONTAINER:/files/
docker restart CONTAINER
```

Replace `CONTAINER` with the container listed by `docker ps`, and `PASSWORD`
with `MARTIN_DB_PASSWORD`.

These templates create new deployments. They do not upgrade or migrate existing
application volumes.
