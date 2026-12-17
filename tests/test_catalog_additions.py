"""Exercise catalog additions through the real feed, PHP MCP and Compose CLI."""
import configparser
import ipaddress
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tomllib
import xml.etree.ElementTree as ET

import pytest
import yaml


ROOT = Path(__file__).resolve().parents[1]
SLUGS = [
    "postgresql", "sftpgo", "wallos", "convertx", "metabase", "adventurelog",
    "qdrant", "valkey", "netbird", "headscale", "memos", "lubelogger", "warracker",
    "spliit", "grist", "firefly-iii", "wanderer", "mailpit", "paperless-gpt", "komodo",
    "donetick", "silverbullet", "kitchenowl", "snipe-it", "opengist", "zipline",
    "bugsink", "openobserve", "docling-serve", "keycloak",
    "kopia", "bichon", "pulse", "tinyauth", "esphome", "litellm", "twenty",
    "formbricks", "documenso", "zammad", "linkwarden", "affine", "openproject",
    "windmill", "mattermost", "jitsi", "yourls", "microbin", "booklore", "sparkyfitness",
    "ente-photos", "plausible", "rallly", "invoiceshelf", "dolibarr", "teable",
    "wishlist", "docspell", "openspeedtest", "synapse",
    "readeck", "tududi", "easyappointments", "opencloud", "seafile", "directus", "nocobase",
    "librechat", "anythingllm", "dify", "rsshub", "commafeed", "myspeed", "whodb", "wakapi",
    "traccar", "librenms", "zabbix", "onetime-secret", "glitchtip",
    "2fauth", "olivetin", "mazanoke", "dufs", "hoppscotch", "rybbit", "sure",
    "libretranslate", "languagetool", "openlist", "slink", "jelu", "dumbdrop",
    "bar-assistant", "ryot", "linkace", "paperless-ai", "fileflows", "maintainerr", "dispatcharr",
    "dockhand", "zoraxy", "checkmk", "phpipam", "victoriametrics", "sonarqube",
    "apache-answer", "chatwoot", "glpi", "kanboard", "typebot", "erpnext", "owncast",
    "mediamtx", "music-assistant", "gamevault", "borgmatic", "zitadel", "profilarr", "cleanuparr",
    "garage", "seaweedfs", "zot", "openbao", "step-ca", "blocky", "roundcube", "nodebb",
    "zulip", "siyuan", "flatnotes", "etherpad", "papra", "pdfding", "cyberchef", "omni-tools",
    "bytebase", "convex", "shoko-server", "workout-cool",
    "spoolman", "cal-diy", "wekan", "taiga", "fider", "lemmy", "movary", "lyrion",
    "komf", "recyclarr", "scrypted", "dbgate", "couchdb", "clickhouse", "questdb",
    "opensearch", "nats", "redpanda", "prefect", "temporal",
    "zigbee2mqtt", "zwave-js-ui", "evcc", "tunarr", "unpackerr",
    "slskd", "jellystat", "diun", "verdaccio", "peertube",
    "neo4j", "suwayomi", "teslamate", "invokeai", "unleash",
    "dependency-track", "crafty-controller", "pinepods", "cross-seed", "ntopng",
    "rocket-chat", "element-web", "collabora-online", "adminer", "radicale",
    "kanidm", "localai", "grafana-loki", "kiwix-serve", "photoview",
    "gramps-web", "snappymail", "docker-mailserver", "wud", "rundeck",
    "restic-rest-server", "owntracks-recorder", "rss-bridge", "espocrm", "mediawiki",
    "wg-easy", "crowdsec", "copyparty", "cloudreve", "kutt", "coder", "onedev", "flagsmith",
    "apache-kafka", "jupyterlab", "overleaf", "calibre-web-automated", "openhab", "misskey",
    "pretix", "inventree", "typesense", "jaeger", "factorio", "endurain",
    "filebrowser-quantum", "gluetun", "coturn", "warpgate", "graylog", "kener", "psono", "langfuse",
    "kroki", "vane", "label-studio", "rstudio", "azuracast", "go2rtc", "pigallery2", "pelican-panel",
    "akaunting", "ezbookkeeping", "tuwunel", "hortusfox", "part-db",
    "openclaw", "portainer-agent",
    "ersatztv", "multi-scrobbler", "ejabberd", "otterwiki", "langflow", "sillytavern", "kokoro-fastapi",
    "open-notebook", "growthbook", "nexus-repository", "chroma", "ferretdb", "frps", "nginx-ui", "oxidized",
    "signoz", "enclosed", "erugo", "limesurvey", "palworld", "keystone", "hermes-agent", "opencode",
    "openhands", "agent-zero", "skyvern", "bolt-diy", "lobehub", "big-agi", "llama-cpp", "llama-swap", "vllm",
    "whisper-asr-webservice", "scriberr", "ebook2audiobook", "moneyprinterturbo", "subgen", "lingarr", "speaches",
    "ragflow", "kotaemon", "crawl4ai", "mcpo",
    "lightrag", "gpustack", "sglang", "mistral-rs", "unsloth", "txtai", "surfsense", "speakr", "presenton",
    "openchamber", "text-generation-webui", "local-deep-research", "sim",
    "pvepilot", "proxcenter", "pegaprox", "proxmox-datacenter-manager", "proxmox-backup-server",
    "pbs-client", "pbs-exporter", "proxlb", "pvmss", "pve-panel", "homelable",
    "prestashop", "evershop",
    "humhub", "remark42", "isso",
    "bunkerweb", "anubis",
    "kong", "hasura", "tyk", "novu",
    "redash", "mathesar", "datasette", "airflow",
    "mailu", "addy",
    "osrm", "valhalla", "open-meteo", "tileserver-gl", "martin",
    "viseron", "kerberos-agent", "openremote", "fhem", "tasmoadmin",
    "mikopbx", "routr", "sipcapture-homer", "teamspeak", "livekit",
]
PHP = shutil.which("php")
STANDALONE = ROOT / ".venv/docker-compose.exe"
COMPOSE = ([str(STANDALONE)] if STANDALONE.is_file() else
           [shutil.which("docker-compose")] if shutil.which("docker-compose") else
           [shutil.which("docker"), "compose"] if shutil.which("docker") else None)
EXAMPLES = {
    "NETBIRD_DOMAIN": "netbird.example.com",
    "LETSENCRYPT_EMAIL": "admin@example.com",
    "HEADSCALE_SERVER_URL": "https://headscale.example.com",
    "SITE_URL": "https://travel.example.com",
    "DJANGO_ADMIN_EMAIL": "admin@example.com",
    "APP_BASE_URL": "https://warranties.example.com",
    "APP_URL": "https://finance.example.com",
    "ORIGIN": "https://trails.example.com",
    "PAPERLESS_BASE_URL": "http://paperless.example.com:8000",
    "OLLAMA_HOST": "http://ollama.example.com:11434",
    "LLM_MODEL": "qwen3:8b",
    "KOMODO_HOST": "https://komodo.example.com",
    "BASE_URL": "https://errors.example.com",
    "BUGSINK_ADMIN_EMAIL": "admin@example.com",
    "ZO_ROOT_USER_EMAIL": "admin@example.com",
    "KC_HOSTNAME": "https://login.example.com",
    "KC_PROXY_TRUSTED_ADDRESSES": "172.20.0.1/32",
    "ENTE_PHOTOS_URL": "https://photos.example.com",
    "ENTE_ALBUMS_URL": "https://albums.example.com",
    "ENTE_ACCOUNTS_URL": "https://accounts.example.com",
    "ENTE_API_URL": "https://api.photos.example.com",
    "ENTE_S3_ENDPOINT": "https://s3.photos.example.com",
    "NEXT_PUBLIC_BASE_URL": "https://meet.example.com",
    "RALLLY_ADMIN_EMAIL": "admin@example.com",
    "SMTP_HOST": "smtp.example.com",
    "SMTP_USER": "admin@example.com",
    "DOLI_URL_ROOT": "https://erp.example.com",
    "PUBLIC_ORIGIN": "https://tables.example.com",
    "SYNAPSE_SERVER_NAME": "matrix.example.com",
    "SYNAPSE_PUBLIC_BASEURL": "https://matrix.example.com/",
    "TINYAUTH_APPURL": "https://auth.example.com",
    "TINYAUTH_AUTH_USERS": "user:$2a$10$UdLYoJ5lgPsC0RKqYH/jMua7zIn0g9kPqWmhYayJYLaZQ/FTmH2/u",
    "TINYAUTH_AUTH_TRUSTEDPROXIES": "172.20.0.1/32",
    "SERVER_URL": "https://crm.example.com",
    "NEXTAUTH_URL": "https://links.example.com/api/v1/auth",
    "YOURLS_SITE": "https://go.example.com",
    "SPARKY_FITNESS_FRONTEND_URL": "https://fitness.example.com",
    "SPARKY_FITNESS_ADMIN_EMAIL": "admin@example.com",
    "NEXT_PUBLIC_WEBAPP_URL": "https://sign.example.com",
    "MAIL_FROM": "noreply@example.com",
    "AFFINE_URL": "https://notes.example.com",
    "OPENPROJECT_HOST_NAME": "projects.example.com",
    "OPENPROJECT_ADMIN_EMAIL": "admin@example.com",
    "MM_SERVICESETTINGS_SITEURL": "https://chat.example.com",
    "ZAMMAD_HOSTNAME": "support.example.com",
    "PUBLIC_URL": "https://meet.example.com",
    "JVB_ADVERTISE_IPS": "203.0.113.10",
    "FORMBRICKS_URL": "https://surveys.example.com",
    "READECK_ALLOWED_HOSTS": "read.example.com",
    "TUDUDI_USER_EMAIL": "admin@example.com",
    "TUDUDI_URL": "https://tasks.example.com",
    "OC_URL": "https://cloud.example.com",
    "SEAFILE_SERVER_HOSTNAME": "files.example.com",
    "INIT_SEAFILE_ADMIN_EMAIL": "admin@example.com",
    "ADMIN_EMAIL": "admin@example.com",
    "INIT_ROOT_EMAIL": "admin@example.com",
    "LIBRECHAT_URL": "https://chat.example.com",
    "WAKAPI_PUBLIC_URL": "https://coding.example.com",
    "ONETIME_HOST": "secrets.example.com",
    "GLITCHTIP_DOMAIN": "https://errors.example.com",
    "DIFY_URL": "https://ai.example.com",
    "DIFY_SOCKET_URL": "wss://ai.example.com",
    "HOPPSCOTCH_URL": "https://api.example.com",
    "HOPPSCOTCH_WS_URL": "wss://api.example.com",
    "BAR_ASSISTANT_URL": "https://bar.example.com",
    "RYOT_URL": "https://tracker.example.com",
    "DUFS_AUTH": "reader:private-test-password@/:rw",
    "DUMBDROP_PIN": "482619",
    "FRONTEND_URL": "https://support.example.com",
    "NEXT_PUBLIC_VIEWER_URL": "https://bots.example.com",
    "NEXT_PUBLIC_SMTP_FROM": "noreply@example.com",
    "SMTP_USERNAME": "smtp-user",
    "ERPNEXT_URL": "https://erp.example.com",
    "MEDIAMTX_PUBLIC_HOST": "203.0.113.10",
    "SERVER_ADMIN_USERNAME": "administrator",
    "ZITADEL_DOMAIN": "auth.example.com",
    "ZITADEL_ADMIN_EMAIL": "admin@example.com",
    "ZITADEL_ADMIN_PASSWORD": "Private-test-Only1!",
    "GARAGE_DEFAULT_ACCESS_KEY": "GK0123456789abcdef0123456789",
    "DOCKER_STEPCA_INIT_DNS_NAMES": "ca.example.com,localhost",
    "ROUNDCUBEMAIL_DEFAULT_HOST": "ssl://imap.example.com",
    "ROUNDCUBEMAIL_SMTP_SERVER": "tls://smtp.example.com",
    "ROUNDCUBEMAIL_DES_KEY": "a" * 24,
    "HOST_NAME": "pdf.example.com",
    "CONVEX_CLOUD_ORIGIN": "https://api.example.com",
    "CONVEX_SITE_ORIGIN": "https://actions.example.com",
    "SHOKO_MEDIA_DIR": "/srv/media/anime",
    "WORKOUT_URL": "https://workout.example.com",
    "SMTP_FROM": "noreply@example.com",
    "ZULIP_HOST": "chat.example.com",
    "ZULIP_ADMIN_EMAIL": "admin@example.com",
    "CALCOM_URL": "https://calendar.example.com",
    "CALENDSO_ENCRYPTION_KEY": "c" * 32,
    "WEKAN_URL": "https://boards.example.com",
    "TAIGA_DOMAIN": "projects.example.com",
    "LEMMY_HOSTNAME": "community.example.com",
    "LEMMY_ADMIN_EMAIL": "admin@example.com",
    "LYRION_BIND_IP": "192.0.2.10",
    "LYRION_MUSIC_DIR": "/srv/music",
    "KOMF_KOMGA_BASE_URI": "http://komga.example.com:25600",
    "SONARR_URL": "http://sonarr.example.com:8989",
    "OS_ADMIN_PASSWORD": "Private-test-Only1!",
    "PREFECT_URL": "https://flows.example.com",
    "TEMPORAL_UI_URL": "http://localhost:8089",
    "POSTGRES_PASSWORD": "1" * 64,
    "MONGO_ROOT_PASSWORD": "2" * 64,
    "MONGO_PASSWORD": "3" * 64,
    "PICTRS_API_KEY": "4" * 64,
    "LEMMY_ADMIN_PASSWORD": "5" * 64,
    "REDIS_PASSWORD": "6" * 64,
    "OS_DASHBOARDS_PASSWORD": "7" * 64,
    "PREFECT_API_PASSWORD": "8" * 64,
    "ROCKETCHAT_URL": "https://chat.example.com",
    "ELEMENT_HOMESERVER_URL": "https://matrix.example.com",
    "ELEMENT_SERVER_NAME": "example.com",
    "aliasgroup1": "https://cloud.example.com:443",
    "KANIDM_DOMAIN": "idm.example.com",
    "PHOTOVIEW_PHOTOS_DIR": "/srv/photos",
    "GRAMPSWEB_BASE_URL": "https://family.example.com",
    "DMS_HOSTNAME": "mail.example.com",
    "DMS_ADMIN_EMAIL": "admin@example.com",
    "DMS_ADMIN_PASSWORD": "9" * 48,
    "ESPOCRM_SITE_URL": "https://crm.example.com",
    "MW_SERVER": "https://wiki.example.com",
    "MW_ADMIN_PASSWORD": "Wiki-admin-0" * 4,
    "WG_HOST": "vpn.example.com",
    "CODER_ACCESS_URL": "https://coder.example.com",
    "OVERLEAF_SITE_URL": "https://latex.example.com",
    "MK_URL": "https://social.example.com/",
    "PRETIX_URL": "https://tickets.example.com",
    "PRETIX_ADMIN_EMAIL": "admin@example.com",
    "PRETIX_MAIL_FROM": "tickets@example.com",
    "INVENTREE_SITE_URL": "https://inventory.example.com",
    "INVENTREE_ADMIN_EMAIL": "admin@example.com",
    "ENDURAIN_HOST": "https://fitness.example.com",
    "ENDURAIN_FERNET_KEY": "YWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWE=",
    "VPN_SERVICE_PROVIDER": "mullvad",
    "TURN_REALM": "turn.example.com",
    "TURN_EXTERNAL_IP": "203.0.113.10",
    "WARPGATE_EXTERNAL_HOST": "bastion.example.com",
    "KENER_ORIGIN": "https://status.example.com",
    "PSONO_URL": "https://psono.example.com",
    "PSONO_USER_DOMAIN": "example.com",
    "PSONO_ADMIN_EMAIL": "admin@example.com",
    "LANGFUSE_URL": "https://langfuse.example.com",
    "LANGFUSE_ADMIN_EMAIL": "admin@example.com",
    "LABEL_STUDIO_USERNAME": "admin@example.com",
    "PIGALLERY2_PHOTOS_DIR": "/srv/photos",
    "PELICAN_APP_URL": "https://panel.example.com",
    "AKAUNTING_URL": "https://accounting.example.com",
    "AKAUNTING_COMPANY_NAME": "Example Ltd",
    "AKAUNTING_COMPANY_EMAIL": "office@example.com",
    "AKAUNTING_ADMIN_EMAIL": "admin@example.com",
    "TUWUNEL_SERVER_NAME": "example.com",
    "TUWUNEL_PUBLIC_URL": "https://matrix.example.com",
    "TUWUNEL_FEDERATION_HOST": "matrix.example.com:443",
    "HORTUSFOX_ADMIN_EMAIL": "admin@example.com",
    "ERSATZTV_MEDIA_DIR": "/srv/media",
    "EJABBERD_MACRO_HOST": "chat.example.com",
    "LIMESURVEY_ADMIN_EMAIL": "admin@example.com",
    "LIMESURVEY_PUBLIC_URL": "https://survey.example.com",
    "OXIDIZED_DEVICE": "192.0.2.10",
    "OXIDIZED_USERNAME": "backup",
    "KEYSTONE_CONTROLLER_HOST": "192.0.2.20",
    "SKYVERN_LLM_MODEL": "OPENAI_GPT5_5",
    "LOBE_ALLOWED_EMAILS": "admin@example.com",
    "SUBGEN_MEDIA_DIR": "/srv/media",
    "LINGARR_MOVIES_DIR": "/srv/movies",
    "LINGARR_TV_DIR": "/srv/tv",
    "SPEAKR_ADMIN_EMAIL": "admin@example.com",
    "PVEPILOT_PROXMOX_HOST": "pve.example.com",
    "PBS_CLIENT_ENDPOINT": "pbs.example.com",
    "PBS_CLIENT_AUTH_ID": "backup@pbs!docker",
    "PBS_CLIENT_SOURCE_DIR": "/srv/backup-source",
    "PBS_EXPORTER_ENDPOINT": "https://pbs.example.com:8007",
    "PROXLB_PROXMOX_HOSTS": "pve1.example.com,192.0.2.21",
    "PVMSS_PROXMOX_URL": "https://pve.example.com:8006/api2/json",
    "PVMSS_ADMIN_PASSWORD_HASH": "$2a$10$UdLYoJ5lgPsC0RKqYH/jMua7zIn0g9kPqWmhYayJYLaZQ/FTmH2/u",
    "PVE_PANEL_PROXMOX_URL": "https://pve.example.com:8006",
    "PVE_PANEL_ADMIN_EMAIL": "admin@example.com",
    "HOMELABLE_PASSWORD_HASH": "$2b$12$RtMbyw17l4N5UGzeXMNAWuzCaVV.XFBY7ZetWheQhxcBDcxahapkG",
    "PRESTASHOP_ADMIN_EMAIL": "admin@example.com",
    "PRESTASHOP_ADMIN_DIR": "admin-7f3k9",
    "ISSO_WEBSITE_URL": "https://blog.example.com",
    "ANUBIS_TARGET": "http://host.docker.internal:8080",
    "NOVU_STORE_ENCRYPTION_KEY": "c" * 32,
    "MAILU_DOMAIN": "example.com",
    "MAILU_HOSTNAMES": "mail.example.com",
    "ADDY_DOMAIN": "example.org",
    "ADDY_HOSTNAME": "mail.example.org",
    "ADDY_ADMIN_USERNAME": "owner",
    "OSRM_PBF_URL": "https://download.geofabrik.de/europe/monaco/monaco-latest.osm.pbf",
    "VALHALLA_PBF_URL": "https://download.geofabrik.de/europe/andorra/andorra-latest.osm.pbf",
    "VALHALLA_THREADS": "",
    "OPENREMOTE_HOSTNAME": "iot.example.com",
    "OPENREMOTE_LE_EMAIL": "",
    "ROUTR_EXTERNAL_ADDRESS": "192.0.2.10",
    "TEAMSPEAK_LICENSE": "accept",
    "LIVEKIT_NODE_IP": "192.0.2.10",
    "LIVEKIT_API_KEY": "APIdockyard",
}


@pytest.fixture(scope="module")
def additions():
    return {slug: yaml.safe_load((ROOT / "apps" / f"{slug}.yaml").read_text(encoding="utf-8"))
            for slug in SLUGS}


def env_for(app):
    values = {}
    for spec in app.get("env", []):
        name = spec["name"]
        values[name] = spec.get("default", EXAMPLES.get(name, "a" * 64))
    for name in {"APP_KEY", "STATIC_CRON_TOKEN", "POCKETBASE_ENCRYPTION_KEY", "OG_SECRET_KEY"} & values.keys():
        values[name] = "b" * 32
    if "DATA_ENCRYPTION_KEY" in values:
        values["DATA_ENCRYPTION_KEY"] = "d" * 32
    if "ZITADEL_MASTERKEY" in values:
        values["ZITADEL_MASTERKEY"] = "e" * 32
    if "ENCRYPTION_SECRET" in values:
        values["ENCRYPTION_SECRET"] = "f" * 32
    if app["slug"] == "typebot":
        values["NEXTAUTH_URL"] = "https://forms.example.com"
    for name in {"NETBIRD_DATASTORE_ENCRYPTION_KEY", "NETBIRD_SESSION_COOKIE_ENCRYPTION_KEY"} & values.keys():
        values[name] = "YWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWE="
    if "SNIPEIT_APP_KEY" in values:
        values["SNIPEIT_APP_KEY"] = "base64:YWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWE="
    if app["slug"] == "invoiceshelf":
        values["APP_KEY"] = "base64:YWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWE="
    if app["slug"] == "twenty":
        values["ENCRYPTION_KEY"] = "YWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWE="
    if app["slug"] == "sparkyfitness":
        values["BETTER_AUTH_SECRET"] = "YWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWE="
    for name in {"ENTE_ENCRYPTION_KEY", "TOTP_VAULT_KEY"} & values.keys():
        values[name] = "YWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWE="
    if "ENTE_HASH_KEY" in values:
        values["ENTE_HASH_KEY"] = "YWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYWFhYQ=="
    if "CREDS_IV" in values:
        values["CREDS_IV"] = "b" * 32
    if "EMAIL_URL" in values:
        values["EMAIL_URL"] = "smtp://mail-user:mail-password@smtp.example.com:587"
    for name in {"S3_ACCESS_KEY_ID", "ENTE_S3_ACCESS_KEY"} & values.keys():
        values[name] = "c" * 32
    return values


@pytest.fixture(scope="module")
def mcp_results(tmp_path_factory, additions):
    if PHP is None:
        pytest.skip("PHP is not installed")
    directory = tmp_path_factory.mktemp("catalog-mcp")
    inputs = directory / "inputs.json"
    inputs.write_text(json.dumps({slug: env_for(app) for slug, app in additions.items()}), encoding="utf-8")
    runner = directory / "probe.php"
    runner.write_text('''<?php
require $argv[1];
$results = [];
foreach (json_decode(file_get_contents($argv[2]), true) as $slug => $values) {
    $app = dockyard_get_app(['slug' => $slug]);
    $secrets = [];
    foreach ($app['env'] as $spec) {
        if ($spec['secret']) {
            $secrets[] = $spec['name'];
            unset($values[$spec['name']]);
        }
    }
    $args = ['slug' => $slug, 'confirm' => true, 'env' => $values, 'local_secrets' => $secrets];
    $results[$slug] = [
        'app' => $app,
        'listed' => dockyard_list_apps(['query' => $slug, 'limit' => 50]),
        'plan' => dockyard_prepare_deploy($args),
        'approved' => dockyard_prepare_deploy($args + ['allow_privileged' => true]),
    ];
}
echo json_encode($results, JSON_THROW_ON_ERROR);
''', encoding="utf-8")
    environment = os.environ.copy()
    environment.pop("DOCKYARD_TEMPLATES_URL", None)
    environment["DOCKYARD_TEMPLATES"] = str(ROOT / "templates.json")
    result = subprocess.run([PHP, str(runner), str(ROOT / "mcp/index.php"), str(inputs)],
                            capture_output=True, text=True, encoding="utf-8", env=environment, timeout=30)
    assert result.returncode == 0, result.stdout + result.stderr
    return json.loads(result.stdout)


@pytest.mark.parametrize("slug", SLUGS)
def test_new_apps_keep_descriptions_setup_notes_and_secrets_in_mcp(additions, mcp_results, slug):
    source = additions[slug]
    result = mcp_results[slug]
    app = result["app"]
    assert app["description"] == source["description"]
    assert app["note"] == source["note"]
    assert len(app["note"]) < 4000
    assert app["kind"] == source["type"]
    assert all(spec["description"] for spec in app["env"])
    for spec in app["env"]:
        if spec["name"] != "TOKEN_TIME" and re.search(r"PASSWORD|SECRET|TOKEN|(?:^|_)KEY$", spec["name"]):
            assert spec["secret"] is True, spec
            assert spec["default"] == "", spec
    assert slug in {item["slug"] for item in result["listed"]["apps"]}
    plan = result["approved"]
    assert plan["description"] == app["description"]
    assert plan["note"] == app["note"]
    assert plan["ready"] is True, plan["blockers"]
    if slug not in {"komodo", "windmill", "anythingllm", "librenms", "dockhand", "phpipam", "music-assistant", "borgmatic", "shoko-server", "lyrion", "scrypted", "zigbee2mqtt", "zwave-js-ui", "diun", "ntopng", "wud", "photoview", "docker-mailserver", "wg-easy", "crowdsec", "coder", "gluetun", "pigallery2", "portainer-agent", "ersatztv", "keystone", "vllm", "subgen", "lingarr", "sglang", "unsloth", "proxmox-datacenter-manager", "pbs-client", "mikopbx"}:
        assert result["plan"]["ready"] is True, result["plan"]["blockers"]
    if source["type"] == "compose":
        assert bool(plan["published_ports"]) is (slug not in {"borgmatic", "recyclarr", "scrypted", "keystone", "proxlb", "pbs-client", "mikopbx"}), slug
        assert not any("${" in port for port in plan["published_ports"])
    if slug in {"valkey", "borgmatic", "recyclarr", "scrypted", "keystone", "proxlb", "pbs-client", "mikopbx"}:
        assert plan["suggested_url"] is None
    if slug == "paperless-gpt":
        assert plan["suggested_url"] == "http://localhost:8087"
    assert not any("zmienne, których plan nie ustawia" in warning for warning in plan["warnings"])
    assert plan["docker"]["compose"]
    assert plan["portainer"]["body"]["stackFileContent"]
    assert not any(spec["default"] for spec in app["env"] if spec["secret"])


def test_komodo_host_access_requires_separate_approval(mcp_results):
    result = mcp_results["komodo"]
    assert result["plan"]["ready"] is False
    assert result["approved"]["ready"] is True
    assert any("docker.sock" in warning for warning in result["plan"]["warnings"])
    assert "host" in result["app"]["description"]


@pytest.mark.parametrize("slug,reason", [("lyrion", "LYRION_MUSIC_DIR"), ("scrypted", "network_mode")])
def test_music_and_camera_host_access_requires_explicit_approval(mcp_results, slug, reason):
    result = mcp_results[slug]
    assert result["plan"]["ready"] is False
    assert result["approved"]["ready"] is True
    assert any(reason in warning for warning in result["plan"]["warnings"])


def test_wishlist_expiry_is_a_duration_and_does_not_request_a_local_secret(mcp_results):
    result = mcp_results["wishlist"]
    expiry = next(spec for spec in result["app"]["env"] if spec["name"] == "TOKEN_TIME")
    assert expiry["secret"] is False
    assert expiry["default"] == "72"
    assert "TOKEN_TIME" not in result["plan"]["secrets_to_set"]
    assert result["plan"]["ready"] is True


def test_tinyauth_user_hashes_are_requested_as_local_secrets(mcp_results):
    result = mcp_results["tinyauth"]
    users = next(spec for spec in result["app"]["env"] if spec["name"] == "TINYAUTH_AUTH_USERS")
    assert users["secret"] is True
    assert users["default"] == ""
    assert "TINYAUTH_AUTH_USERS" in result["plan"]["secrets_to_set"]
    assert EXAMPLES["TINYAUTH_AUTH_USERS"] not in json.dumps(result)


def test_siyuan_access_code_is_local_secret_and_authentication_stays_enabled(mcp_results):
    result = mcp_results["siyuan"]
    spec = next(item for item in result["app"]["env"] if item["name"] == "SIYUAN_ACCESS_AUTH_CODE")
    assert spec["secret"] is True and spec["default"] == ""
    assert "SIYUAN_ACCESS_AUTH_CODE" in result["plan"]["secrets_to_set"]
    compose = yaml.safe_load(result["plan"]["docker"]["compose"])
    app = next(iter(compose["services"].values()))
    assert app["command"] == "serve --workspace=/siyuan/workspace"
    assert "SIYUAN_ACCESS_AUTH_CODE_BYPASS" not in app["environment"]


def test_roundcube_key_and_pdfding_private_registration_survive_feed_conversion(mcp_results):
    roundcube = mcp_results["roundcube"]["plan"]
    assert "ROUNDCUBEMAIL_DES_KEY" in roundcube["secrets_to_set"]
    pdfding = mcp_results["pdfding"]["app"]
    values = {item["name"]: item["default"] for item in pdfding["env"]}
    assert values["DISABLE_USER_SIGNUP"] == "TRUE"
    assert values["SESSION_COOKIE_SECURE"] == values["CSRF_COOKIE_SECURE"] == "TRUE"


def test_windmill_worker_privileges_require_explicit_approval(mcp_results):
    result = mcp_results["windmill"]
    assert result["plan"]["ready"] is False
    assert result["approved"]["ready"] is True
    assert "privileged" in result["app"]["description"]


@pytest.mark.parametrize("slug,capability", [("anythingllm", "SYS_ADMIN"), ("librenms", "NET_ADMIN")])
def test_browser_and_network_polling_capabilities_require_explicit_approval(mcp_results, slug, capability):
    result = mcp_results[slug]
    assert result["plan"]["ready"] is False
    assert result["approved"]["ready"] is True
    assert capability in result["app"]["description"]
    assert any("cap_add" in warning for warning in result["plan"]["warnings"])


@pytest.mark.parametrize("slug,name", [("librechat", "CREDS_IV"), ("librenms", "LIBRENMS_SNMP_COMMUNITY"), ("glitchtip", "EMAIL_URL"), ("dufs", "DUFS_AUTH"), ("dumbdrop", "DUMBDROP_PIN"), ("borgmatic", "BORG_PASSPHRASE")])
def test_unusually_named_credentials_are_requested_locally(additions, mcp_results, slug, name):
    result = mcp_results[slug]
    field = next(spec for spec in result["app"]["env"] if spec["name"] == name)
    assert field["secret"] is True
    assert field["default"] == ""
    assert name in result["plan"]["secrets_to_set"]
    assert env_for(additions[slug])[name] not in json.dumps(result)


def test_sql_stacks_reuse_the_catalog_postgresql_image_and_keep_databases_private(additions):
    image = additions["postgresql"]["image"]
    for slug in ["metabase", "warracker", "spliit", "firefly-iii", "zipline", "bugsink", "keycloak",
                 "ente-photos", "plausible", "rallly", "teable", "docspell", "synapse"]:
        stack = yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))
        database = stack["services"]["db"]
        assert database["image"] == image
        assert not database.get("ports")
        assert "database:/var/lib/postgresql" in database["volumes"]


def test_missing_batch_reuses_postgresql_except_for_required_vector_extension(additions):
    standard = additions["postgresql"]["image"]
    for slug in ["litellm", "twenty", "documenso", "zammad", "linkwarden", "openproject", "windmill", "mattermost", "sparkyfitness"]:
        database = yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))["services"]["db"]
        assert database["image"] == standard
        assert not database.get("ports")
        assert "database:/var/lib/postgresql" in database["volumes"]
    for slug in ["affine", "formbricks"]:
        database = yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))["services"]["db"]
        assert database["image"] == "pgvector/pgvector:pg18-bookworm"
        assert "pgvector" in additions[slug]["description"]
        assert not database.get("ports")


def test_next_twenty_sql_stacks_reuse_the_catalog_database_image(additions):
    standard = additions["postgresql"]["image"]
    for slug in ["directus", "nocobase", "traccar", "zabbix", "glitchtip", "dify"]:
        stack = yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))
        database = stack["services"]["db_postgres" if slug == "dify" else "db"]
        assert database["image"] == standard
        assert "database:/var/lib/postgresql" in database["volumes"]
        assert not database.get("ports")


def test_proposed_twenty_databases_and_local_frontends(additions):
    standard = additions["postgresql"]["image"]
    for slug in ["hoppscotch", "rybbit", "sure", "ryot"]:
        services = yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))["services"]
        assert services["db"]["image"] == standard
        assert "database:/var/lib/postgresql" in services["db"]["volumes"]
    for slug in ["olivetin", "hoppscotch", "rybbit", "sure", "libretranslate", "languagetool",
                 "bar-assistant", "ryot", "linkace", "paperless-ai", "fileflows"]:
        services = yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))["services"]
        for service in services.values():
            assert all(port.startswith("127.0.0.1:") for port in service.get("ports", []))
            assert not service.get("privileged")
            assert not any("docker.sock" in str(volume) for volume in service.get("volumes", []))
        for name in {"db", "redis", "clickhouse", "meilisearch"} & services.keys():
            assert not services[name].get("ports")


@pytest.mark.parametrize("slug,warning", [("dockhand", "docker.sock"), ("phpipam", "cap_add"),
                                          ("music-assistant", "host"), ("borgmatic", "BACKUP_SOURCE")])
def test_infrastructure_host_access_requires_explicit_approval(mcp_results, slug, warning):
    result = mcp_results[slug]
    assert result["plan"]["ready"] is False
    assert result["approved"]["ready"] is True
    assert any(warning in item for item in result["plan"]["warnings"])


@pytest.mark.parametrize("slug,warning", [("zigbee2mqtt", "devices"), ("zwave-js-ui", "devices"), ("diun", "docker.sock")])
def test_adapter_and_image_watch_host_access_requires_approval(mcp_results, slug, warning):
    result = mcp_results[slug]
    assert result["plan"]["ready"] is False
    assert result["approved"]["ready"] is True
    assert any(warning in item for item in result["plan"]["warnings"])
    assert any(word in result["app"]["description"].lower() for word in ("device", "socket"))


def test_jellystat_and_peertube_reuse_private_catalog_postgres(additions):
    image = additions["postgresql"]["image"]
    for slug in ["jellystat", "peertube"]:
        database = yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))["services"]["db"]
        assert database["image"] == image
        assert not database.get("ports")
        assert "database:/var/lib/postgresql" in database["volumes"]


def test_graph_flags_telemetry_and_podcasts_reuse_private_catalog_postgres(additions):
    image = additions["postgresql"]["image"]
    for slug in ["teslamate", "unleash", "pinepods", "dependency-track"]:
        database = yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))["services"]["db"]
        assert database["image"] == image
        assert not database.get("ports")
        assert "database:/var/lib/postgresql" in database["volumes"]
    pinepods = yaml.safe_load((ROOT / additions["pinepods"]["compose"]).read_text(encoding="utf-8"))["services"]
    assert pinepods["valkey"]["image"] == additions["valkey"]["image"]
    assert not pinepods["valkey"].get("ports")
    teslamate = yaml.safe_load((ROOT / additions["teslamate"]["compose"]).read_text(encoding="utf-8"))["services"]
    assert teslamate["grafana"]["image"] == "teslamate/grafana:latest"
    assert teslamate["mosquitto"]["command"] == "mosquitto -c /mosquitto-no-auth.conf"
    assert not teslamate["mosquitto"].get("ports")


def test_suwayomi_lists_downloads_before_the_data_directory(additions):
    paths = [volume["container"] for volume in additions["suwayomi"]["volumes"]]
    assert paths[0].endswith("/downloads")
    assert paths[1] == "/home/suwayomi/.local/share/Tachidesk"


def test_invokeai_documents_gpu_access_without_reserving_a_device(additions):
    service = yaml.safe_load((ROOT / additions["invokeai"]["compose"]).read_text(encoding="utf-8"))["services"]["invokeai"]
    assert "deploy" not in service
    assert not service.get("devices")
    assert "GPU" in additions["invokeai"]["description"]


def test_cross_seed_runs_as_the_torrent_client_user(additions):
    service = yaml.safe_load((ROOT / additions["cross-seed"]["compose"]).read_text(encoding="utf-8"))["services"]["cross-seed"]
    assert service["user"] == "${PUID:-1000}:${PGID:-1000}"
    assert service["command"] == "daemon"


def test_dependency_track_api_url_is_reached_by_the_browser(additions):
    spec = next(item for item in additions["dependency-track"]["env"] if item["name"] == "API_BASE_URL")
    assert spec["default"] == "http://127.0.0.1:8080"
    text = (ROOT / additions["dependency-track"]["compose"]).read_text(encoding="utf-8")
    assert "http://apiserver" not in text
    assert "jdbc:postgresql://db:5432/dtrack" in text


@pytest.mark.parametrize("slug,warning", [("ntopng", "host")])
def test_ntopng_host_network_requires_approval(mcp_results, slug, warning):
    result = mcp_results[slug]
    assert result["plan"]["ready"] is False
    assert result["approved"]["ready"] is True
    assert any(warning in item for item in result["plan"]["warnings"])
    assert "host" in result["app"]["description"].lower()
    assert "admin/admin" in result["app"]["description"]


def test_infrastructure_postgresql_storage_and_private_databases(additions):
    for slug in ["sonarqube", "chatwoot", "typebot", "gamevault", "zitadel"]:
        services = yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))["services"]
        assert "database:/var/lib/postgresql" in services["db"]["volumes"]
        assert not services["db"].get("ports")
        if slug == "chatwoot":
            assert services["db"]["image"] == "pgvector/pgvector:pg18-bookworm"
        else:
            assert services["db"]["image"] == additions["postgresql"]["image"]
    for slug in ["phpipam", "glpi", "erpnext"]:
        services = yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))["services"]
        assert not services["db"].get("ports")


def test_checkmk_platform_and_sonarqube_required_host_limits(additions):
    checkmk = yaml.safe_load((ROOT / additions["checkmk"]["compose"]).read_text(encoding="utf-8"))["services"]["checkmk"]
    assert checkmk["platform"] == "linux/amd64"
    assert "/opt/omd/sites/cmk/tmp:uid=1000,gid=1000" in checkmk["tmpfs"]
    sonar = yaml.safe_load((ROOT / additions["sonarqube"]["compose"]).read_text(encoding="utf-8"))["services"]["sonarqube"]
    assert sonar["ulimits"]["nofile"]["soft"] >= 131072
    assert sonar["ulimits"]["nproc"] >= 8192
    assert "vm.max_map_count >= 524288" in additions["sonarqube"]["note"]


def assert_bind_refuses_to_create_host_path(mount, compose_text):
    """The file Compose reads must opt out, and the normalized mount must not ask to create the path.

    Compose v2.40 stores the field as a bool with omitempty, so an explicit
    false renders as `"bind": {}`. Compose v5 stores it as OptOut with
    omitzero, so false is emitted and the default true renders as `"bind": {}`.
    In both versions the bind object is present and is not true, which selects
    the Mount API and does not create a missing host directory. Dropping the
    bind block is the unsafe result: Compose falls back to the legacy bind
    string and creates the directory.
    """
    assert "create_host_path: false" in compose_text
    bind = mount.get("bind")
    assert isinstance(bind, dict), "bind options were dropped; Compose would create the missing host path"
    assert bind.get("create_host_path", False) is False


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_compose_keeps_create_host_path_false_distinct_from_omitted(tmp_path):
    compose = tmp_path / "docker-compose.yml"
    compose.write_text("""services:
  off:
    image: busybox:latest
    volumes:
      - type: bind
        source: /tmp/missing-off
        target: /data
        bind:
          create_host_path: false
  on:
    image: busybox:latest
    volumes:
      - type: bind
        source: /tmp/missing-on
        target: /data
        bind:
          create_host_path: true
  omitted:
    image: busybox:latest
    volumes:
      - type: bind
        source: /tmp/missing-omitted
        target: /data
""", encoding="utf-8")
    empty = tmp_path / "empty.env"
    empty.write_text("", encoding="utf-8")
    result = subprocess.run(
        COMPOSE + ["--project-directory", str(tmp_path), "--env-file", str(empty), "-f", str(compose), "config", "--format", "json"],
        capture_output=True, text=True, encoding="utf-8", timeout=30,
    )
    assert result.returncode == 0, result.stderr
    services = json.loads(result.stdout)["services"]
    off = services["off"]["volumes"][0]
    on = services["on"]["volumes"][0]
    omitted = services["omitted"]["volumes"][0]
    source = compose.read_text(encoding="utf-8")
    assert_bind_refuses_to_create_host_path(off, source)
    # Explicit true is rendered as true on Compose v2 and omitted inside a
    # present bind object on Compose v5, where true is the default. It must
    # not render as false, and it must not collapse into the omitted form.
    on_bind = on.get("bind")
    assert isinstance(on_bind, dict)
    assert on_bind.get("create_host_path") is not False
    assert "bind" not in omitted


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
@pytest.mark.parametrize("slug", SLUGS)
def test_mcp_deployments_resolve_with_the_real_compose_parser(tmp_path, additions, mcp_results, slug):
    plan = mcp_results[slug]["approved"]
    compose = tmp_path / "docker-compose.yml"
    compose.write_text(plan["docker"]["compose"], encoding="utf-8")
    # Use explicit test values instead of CHANGEME to validate length-sensitive configs.
    environment = {name: value for name, value in os.environ.items()
                   if name not in {spec["name"] for app in additions.values() for spec in app.get("env", [])}}
    environment.update(env_for(additions[slug]))
    empty = tmp_path / "empty.env"
    empty.write_text("", encoding="utf-8")
    result = subprocess.run(COMPOSE + ["--project-directory", str(tmp_path), "--env-file", str(empty),
                                      "-f", str(compose), "config", "--format", "json"],
                            capture_output=True, text=True, encoding="utf-8", env=environment, timeout=30)
    assert result.returncode == 0, result.stderr
    parsed = json.loads(result.stdout)
    for service in parsed["services"].values():
        assert "build" not in service
        assert not service.get("env_file")
    for name, config in parsed.get("configs", {}).items():
        assert "file" not in config
        if slug not in {"formbricks", "zammad", "dify", "llama-swap", "txtai"}:
            assert "${" not in config["content"]
        if slug == "headscale" or (slug == "netbird" and name == "server-config"):
            assert isinstance(yaml.safe_load(config["content"]), dict)
    if slug in {"metabase", "warracker", "spliit", "firefly-iii", "zipline", "bugsink", "keycloak", "snipe-it"}:
        services = parsed["services"]
        password = services["db"]["environment"].get("POSTGRES_PASSWORD", services["db"]["environment"].get("MARIADB_PASSWORD"))
        app = services.get(slug, services.get("app"))
        if slug == "metabase":
            assert app["environment"]["MB_DB_PASS"] == password
        elif slug == "spliit":
            assert f":{password}@db:5432/" in app["environment"]["POSTGRES_PRISMA_URL"]
        elif slug == "bugsink":
            assert f":{password}@db:5432/" in app["environment"]["DATABASE_URL"]
            assert app["environment"]["CREATE_SUPERUSER"] == "admin@example.com:" + env_for(additions[slug])["BUGSINK_ADMIN_PASSWORD"]
        elif slug == "zipline":
            assert app["environment"]["DATABASE_PASSWORD"] == password
            assert app["environment"]["DATABASE_NAME"] == services["db"]["environment"]["POSTGRES_DB"]
        elif slug == "keycloak":
            assert app["environment"]["KCRAW_DB_PASSWORD"] == password
            assert app["command"] == ["start"]
            assert app["ports"][0]["host_ip"] == "127.0.0.1"
            assert app["environment"]["KC_PROXY_TRUSTED_ADDRESSES"] == EXAMPLES["KC_PROXY_TRUSTED_ADDRESSES"]
        else:
            assert app["environment"]["DB_PASSWORD"] == password
        if slug == "snipe-it":
            assert app["environment"]["DB_USERNAME"] == services["db"]["environment"]["MARIADB_USER"]
            assert app["environment"]["DB_DATABASE"] == services["db"]["environment"]["MARIADB_DATABASE"]
            assert "MYSQL_ROOT_PASSWORD" not in app["environment"]
            assert "MARIADB_ROOT_PASSWORD" not in app["environment"]
            assert not services["db"].get("ports")
    if slug == "docling-serve":
        app = next(iter(parsed["services"].values()))
        assert app["environment"]["DOCLING_SERVE_API_KEY"]
        assert app["environment"]["DOCLING_DEVICE"] == "cpu"
        assert app["environment"]["DOCLING_SERVE_ENABLE_UI"] == "false"
        assert not app.get("devices")
    services = parsed["services"]
    if slug == "ente-photos":
        config = yaml.safe_load(parsed["configs"]["museum-config"]["content"])
        bucket = config["s3"]["b2-eu-cen"]
        storage = services["storage"]["environment"]
        assert bucket["key"] == storage["MINIO_ROOT_USER"]
        assert bucket["secret"] == storage["MINIO_ROOT_PASSWORD"]
        assert bucket["endpoint"] == EXAMPLES["ENTE_S3_ENDPOINT"]
        assert config["s3"]["are_local_buckets"] is False
        assert services["museum"]["environment"]["ENTE_DB_PASSWORD"] == services["db"]["environment"]["POSTGRES_PASSWORD"]
        assert services["web"]["environment"]["ENTE_API_ORIGIN"] == EXAMPLES["ENTE_API_URL"]
        assert config["apps"]["accounts"] == EXAMPLES["ENTE_ACCOUNTS_URL"]
        assert config["apps"]["public-albums"] == EXAMPLES["ENTE_ALBUMS_URL"]
        assert services["museum"]["depends_on"]["storage-init"]["condition"] == "service_completed_successfully"
        assert services["storage"]["volumes"][0]["type"] == "volume"
    elif slug == "plausible":
        web = services["plausible"]["environment"]
        assert f":{services['db']['environment']['POSTGRES_PASSWORD']}@db:5432/" in web["DATABASE_URL"]
        events = services["events"]["environment"]
        assert f"{events['CLICKHOUSE_USER']}:{events['CLICKHOUSE_PASSWORD']}@events:8123/{events['CLICKHOUSE_DB']}" in web["CLICKHOUSE_DATABASE_URL"]
        for config in parsed["configs"].values():
            assert ET.fromstring(config["content"]).tag == "clickhouse"
        assert not services["events"].get("ports")
    elif slug == "rallly":
        web = services["rallly"]["environment"]
        storage = services["garage"]["environment"]
        assert web["S3_ACCESS_KEY_ID"] == storage["GARAGE_DEFAULT_ACCESS_KEY"]
        assert web["S3_SECRET_ACCESS_KEY"] == storage["GARAGE_DEFAULT_SECRET_KEY"]
        assert web["S3_BUCKET_NAME"] == storage["GARAGE_DEFAULT_BUCKET"]
        assert web["ALLOWED_EMAILS"] == web["INITIAL_ADMIN_EMAIL"] == EXAMPLES["RALLLY_ADMIN_EMAIL"]
        config = tomllib.loads(parsed["configs"]["garage-config"]["content"])
        assert config["s3_api"]["api_bind_addr"].endswith(":3900")
        assert not services["garage"].get("ports")
        assert "license" in additions[slug]["description"]
    elif slug == "dolibarr":
        web = services["dolibarr"]["environment"]
        database = services["db"]["environment"]
        assert web["DOLI_DB_PASSWORD"] == database["MARIADB_PASSWORD"]
        assert web["DOLI_DB_USER"] == database["MARIADB_USER"]
        assert web["DOLI_DB_NAME"] == database["MARIADB_DATABASE"]
        assert "MARIADB_ROOT_PASSWORD" not in web
        assert web["DOLI_INSTANCE_UNIQUE_ID"] == env_for(additions[slug])["DOLIBARR_SECRET_ID"]
        assert not services["db"].get("ports")
    elif slug == "teable":
        web = services["teable"]["environment"]
        assert f":{services['db']['environment']['POSTGRES_PASSWORD']}@db:5432/" in web["PRISMA_DATABASE_URL"]
        assert f":{services['cache']['environment']['REDIS_PASSWORD']}@cache:6379/" in web["BACKEND_CACHE_REDIS_URI"]
        assert not services["cache"].get("ports")
    elif slug == "docspell":
        for name in ["restserver", "joex"]:
            assert services[name]["platform"] == "linux/amd64"
        assert "AMD64" in additions[slug]["description"]
        assert not services["joex"].get("ports")
        assert services["restserver"]["environment"]["DOCSPELL_SERVER_BACKEND_SIGNUP_MODE"] == "invite"
        assert services["restserver"]["environment"]["DOCSPELL_SERVER_BACKEND_JDBC_PASSWORD"] == services["joex"]["environment"]["DOCSPELL_JOEX_JDBC_PASSWORD"] == services["db"]["environment"]["POSTGRES_PASSWORD"]
    elif slug == "synapse":
        config = yaml.safe_load(parsed["configs"]["homeserver-config"]["content"])
        assert config["database"]["args"]["password"] == services["db"]["environment"]["POSTGRES_PASSWORD"]
        assert "--locale=C" in services["db"]["environment"]["POSTGRES_INITDB_ARGS"]
        assert config["server_name"] == services["init"]["environment"]["SYNAPSE_SERVER_NAME"]
        assert config["signing_key_path"] == "/data/" + config["server_name"] + ".signing.key"
        assert services["init"]["volumes"] == services["synapse"]["volumes"]
        assert config["enable_registration"] is False
        assert services["init"]["command"] == ["generate"]
        assert services["synapse"]["ports"][0]["host_ip"] == "127.0.0.1"
    elif slug == "tinyauth":
        web = next(iter(services.values()))
        assert web["environment"]["TINYAUTH_AUTH_USERS"].replace("$$", "$") == EXAMPLES["TINYAUTH_AUTH_USERS"]
    elif slug == "twenty":
        assert services["server"]["environment"]["PG_DATABASE_URL"] == services["worker"]["environment"]["PG_DATABASE_URL"]
        assert services["server"]["environment"]["ENCRYPTION_KEY"] == services["worker"]["environment"]["ENCRYPTION_KEY"]
        assert services["server"]["volumes"] == services["worker"]["volumes"]
        assert services["worker"]["depends_on"]["server"]["condition"] == "service_healthy"
    elif slug == "documenso":
        web = services["documenso"]["environment"]
        assert web["NEXT_PRIVATE_DATABASE_URL"] == web["NEXT_PRIVATE_DIRECT_DATABASE_URL"]
        assert f":{services['db']['environment']['POSTGRES_PASSWORD']}@db:5432/" in web["NEXT_PRIVATE_DATABASE_URL"]
        assert web["NEXT_PRIVATE_SIGNING_LOCAL_FILE_CONTENTS"] == env_for(additions[slug])["DOCUMENSO_SIGNING_CERTIFICATE_SECRET"]
        assert not services["documenso"].get("volumes")
        assert web["NEXT_PUBLIC_UPLOAD_TRANSPORT"] == "database"
    elif slug == "affine":
        assert services["affine"]["environment"]["DATABASE_URL"] == services["migration"]["environment"]["DATABASE_URL"]
        assert services["affine"]["volumes"] == services["migration"]["volumes"] == services["config-init"]["volumes"]
        assert services["affine"]["depends_on"]["migration"]["condition"] == "service_completed_successfully"
        assert services["migration"]["depends_on"]["config-init"]["condition"] == "service_completed_successfully"
    elif slug == "linkwarden":
        assert services["linkwarden"]["environment"]["MEILI_MASTER_KEY"] == services["search"]["environment"]["MEILI_MASTER_KEY"]
    elif slug == "openproject":
        for name in ["web", "worker", "cron", "seeder"]:
            assert services[name]["environment"]["DATABASE_URL"] == services["web"]["environment"]["DATABASE_URL"]
            assert services[name]["volumes"] == services["web"]["volumes"]
        assert services["web"]["environment"]["OPENPROJECT_COLLABORATIVE__EDITING__HOCUSPOCUS__SECRET"] == services["hocuspocus"]["environment"]["SECRET"]
        assert services["web"]["environment"]["OPENPROJECT_SEED__ADMIN__USER__PASSWORD"] == env_for(additions[slug])["OPENPROJECT_ADMIN_PASSWORD"]
    elif slug == "jitsi":
        assert services["prosody"]["environment"]["JICOFO_AUTH_PASSWORD"] == services["jicofo"]["environment"]["JICOFO_AUTH_PASSWORD"]
        assert services["prosody"]["environment"]["JVB_AUTH_PASSWORD"] == services["jvb"]["environment"]["JVB_AUTH_PASSWORD"]
        media = services["jvb"]["ports"][0]
        assert media["protocol"] == "udp"
        assert int(media["published"]) == media["target"] == int(services["jvb"]["environment"]["JVB_PORT"])
        initialized = {mount["source"] for mount in services["volume-init"]["volumes"]}
        for name in ["web", "prosody", "jicofo", "jvb"]:
            assert services[name]["read_only"] is True
            assert {mount["source"] for mount in services[name]["volumes"]} <= initialized
            assert services[name]["depends_on"]["volume-init"]["condition"] == "service_completed_successfully"
        assert services["prosody"]["environment"]["ENABLE_AUTH"] == "1"
    elif slug == "zammad":
        web = services["zammad-railsserver"]["environment"]
        database = services["db"]["environment"]
        assert web["POSTGRESQL_PASS"] == database["ZAMMAD_DB_PASS"]
        assert web["POSTGRESQL_USER"] != database["POSTGRES_USER"]
        assert web["POSTGRESQL_DB_CREATE"] == "false"
        assert "CREATE ROLE zammad LOGIN" in parsed["configs"]["database-init"]["content"]
        assert services["zammad-railsserver"]["depends_on"]["zammad-init"]["condition"] == "service_completed_successfully"
    elif slug == "formbricks":
        web = services["formbricks"]["environment"]
        assert web["AUTHZED_TOKEN"] == services["spicedb"]["environment"]["SPICEDB_GRPC_PRESHARED_KEY"]
        assert web["HUB_API_KEY"] == services["hub"]["environment"]["API_KEY"]
        assert web["CUBEJS_API_SECRET"] == services["cube"]["environment"]["CUBEJS_API_SECRET"]
        assert services["formbricks"]["depends_on"]["authzed-initialize"]["condition"] == "service_completed_successfully"
        assert services["hub-migrate"]["depends_on"]["formbricks-migrate"]["condition"] == "service_completed_successfully"
        assert services["authzed-initialize"]["depends_on"]["spicedb"]["condition"] == "service_healthy"
        assert "${CUBE}.user_id" in parsed["configs"]["cube-model"]["content"].replace("$$", "$")
        node = shutil.which("node")
        if node:
            for name in ["cube-config", "cube-model"]:
                javascript = tmp_path / f"{name}.js"
                javascript.write_text(parsed["configs"][name]["content"].replace("$$", "$"), encoding="utf-8")
                checked = subprocess.run([node, "--check", str(javascript)], capture_output=True, text=True, timeout=20)
                assert checked.returncode == 0, checked.stderr
        assert "GNU AFFERO GENERAL PUBLIC LICENSE" in (ROOT / "stacks/formbricks/LICENSE.upstream").read_text(encoding="utf-8")
    elif slug == "sparkyfitness":
        server = services["server"]["environment"]
        assert server["SPARKY_FITNESS_DB_PASSWORD"] == services["db"]["environment"]["POSTGRES_PASSWORD"]
        assert services["frontend"]["environment"]["SPARKY_FITNESS_SERVER_HOST"] == "server"
        assert int(services["frontend"]["environment"]["SPARKY_FITNESS_SERVER_PORT"]) == int(server["SPARKY_FITNESS_SERVER_PORT"])
    elif slug == "librechat":
        mongo = services["mongodb"]["environment"]
        web = services["librechat"]
        assert f":{mongo['MONGO_INITDB_ROOT_PASSWORD']}@mongodb:27017/LibreChat?authSource=admin" in web["environment"]["MONGO_URI"]
        assert not services["mongodb"].get("ports")
        assert web["environment"]["SEARCH"] == "false"
        assert web["ports"][0]["host_ip"] == "127.0.0.1"
    elif slug == "anythingllm":
        web = services["anythingllm"]
        assert web["environment"]["STORAGE_DIR"] == "/app/server/storage"
        assert any(mount["target"] == "/app/server/storage" for mount in web["volumes"])
        assert "/app/server/storage/runtime.env" in web["command"][0]
        assert web["ports"][0]["host_ip"] == "127.0.0.1"
    elif slug == "seafile":
        web = services["seafile"]["environment"]
        assert web["SEAFILE_MYSQL_DB_PASSWORD"] == env_for(additions[slug])["SEAFILE_MYSQL_DB_PASSWORD"]
        assert web["INIT_SEAFILE_MYSQL_ROOT_PASSWORD"] == services["db"]["environment"]["MARIADB_ROOT_PASSWORD"]
        assert web["REDIS_PASSWORD"] == services["redis"]["environment"]["REDIS_PASSWORD"]
        assert web["ENABLE_SEADOC"] == web["ENABLE_NOTIFICATION_SERVER"] == web["ENABLE_SEAFILE_AI"] == "false"
        assert not services["db"].get("ports")
        assert not services["redis"].get("ports")
    elif slug == "traccar":
        config = parsed["configs"]["traccar-config"]["content"]
        entries = {entry.attrib["key"]: entry.text for entry in ET.fromstring(config)}
        assert entries["database.password"] == services["db"]["environment"]["POSTGRES_PASSWORD"]
        assert entries["database.driver"] == "org.postgresql.Driver"
        assert {p["protocol"] for p in services["traccar"]["ports"] if p["target"] == 5055} == {"tcp", "udp"}
    elif slug == "zabbix":
        password = services["db"]["environment"]["POSTGRES_PASSWORD"]
        assert services["server"]["environment"]["POSTGRES_PASSWORD"] == services["web"]["environment"]["POSTGRES_PASSWORD"] == password
        assert services["web"]["ports"][0]["host_ip"] == "127.0.0.1"
    elif slug == "dify":
        api = services["api"]["environment"]
        plugin = services["plugin_daemon"]["environment"]
        agent = services["agent_backend"]["environment"]
        assert api["DB_PASSWORD"] == plugin["DB_PASSWORD"] == services["db_postgres"]["environment"]["POSTGRES_PASSWORD"]
        assert api["REDIS_PASSWORD"] == plugin["REDIS_PASSWORD"] == services["redis"]["environment"]["REDISCLI_AUTH"]
        assert plugin["REDIS_HOST"] == api["REDIS_HOST"] == "redis"
        assert api["PLUGIN_DAEMON_KEY"] == plugin["SERVER_KEY"] == agent["DIFY_AGENT_PLUGIN_DAEMON_API_KEY"]
        assert api["INNER_API_KEY_FOR_PLUGIN"] == plugin["DIFY_INNER_API_KEY"] == agent["DIFY_AGENT_INNER_API_KEY"]
        assert api["AGENT_BACKEND_API_TOKEN"] == agent["DIFY_AGENT_API_TOKEN"]
        assert services["local_sandbox"]["environment"]["SHELLCTL_AUTH_TOKEN"] == agent["DIFY_AGENT_LOCAL_SANDBOX_AUTH_TOKEN"]
        assert api["CODE_EXECUTION_API_KEY"] == services["sandbox"]["environment"]["API_KEY"]
        vector = services["weaviate"]["environment"]
        assert api["WEAVIATE_API_KEY"] == vector["AUTHENTICATION_APIKEY_ALLOWED_KEYS"]
        assert vector["AUTHENTICATION_ANONYMOUS_ACCESS_ENABLED"] == "false"
        for name in ["worker", "worker_beat", "api_websocket"]:
            assert services[name]["environment"]["MIGRATION_ENABLED"] == "false"
            assert services[name]["depends_on"]["api"]["condition"] == "service_healthy"
            assert services[name]["volumes"] == services["api"]["volumes"]
        assert {name for name, service in services.items() if service.get("ports")} == {"nginx"}
        assert services["nginx"]["ports"][0]["host_ip"] == "127.0.0.1"
        for name in ["sandbox", "local_sandbox"]:
            assert all(parsed["networks"][network]["internal"] for network in services[name]["networks"])
        nginx = parsed["configs"]["nginx-default"]["content"].replace("$$", "$")
        assert "api_websocket:5001" in nginx and "$http_upgrade" in nginx
        assert "CREATE DATABASE dify_plugin OWNER dify" in parsed["configs"]["database-init"]["content"]
        assert "additional conditions" in (ROOT / "stacks/dify/LICENSE.upstream").read_text(encoding="utf-8")
    elif slug == "hoppscotch":
        services = parsed["services"]
        app = services["hoppscotch"]
        assert app["environment"] == services["migrate"]["environment"]
        assert app["depends_on"]["migrate"]["condition"] == "service_completed_successfully"
        assert services["migrate"]["working_dir"] == "/dist/backend"
        assert services["migrate"]["command"] == ["sh", "-c", "pnpm exec prisma migrate deploy"]
        assert ":" + services["db"]["environment"]["POSTGRES_PASSWORD"] + "@db:5432/" in app["environment"]["DATABASE_URL"]
        assert app["environment"]["VITE_BACKEND_WS_URL"] == EXAMPLES["HOPPSCOTCH_WS_URL"] + "/backend/graphql"
        assert app["environment"]["VITE_ADMIN_URL"] == EXAMPLES["HOPPSCOTCH_URL"] + "/admin"
        assert app["environment"]["ENABLE_SUBPATH_BASED_ACCESS"] == "true"
        assert any(volume["target"] == "/data" for volume in app["volumes"])
    elif slug == "rybbit":
        services = parsed["services"]
        backend = services["backend"]["environment"]
        assert backend["POSTGRES_PASSWORD"] == services["db"]["environment"]["POSTGRES_PASSWORD"]
        assert backend["CLICKHOUSE_PASSWORD"] == services["clickhouse"]["environment"]["CLICKHOUSE_PASSWORD"]
        assert backend["REDIS_PASSWORD"] == services["redis"]["environment"]["REDISCLI_AUTH"]
        assert backend["BASE_URL"] == services["client"]["environment"]["NEXT_PUBLIC_BACKEND_URL"]
        assert {name for name, service in services.items() if service.get("ports")} == {"web"}
        for name, spec in parsed["configs"].items():
            if name.startswith("clickhouse_"):
                ET.fromstring(spec["content"])
    elif slug == "sure":
        services = parsed["services"]
        web = services["web"]["environment"]
        assert web == services["worker"]["environment"]
        assert web["POSTGRES_PASSWORD"] == services["db"]["environment"]["POSTGRES_PASSWORD"]
        assert services["redis"]["environment"]["REDISCLI_AUTH"] in web["REDIS_URL"]
        assert services["worker"]["depends_on"]["web"]["condition"] == "service_healthy"
    elif slug == "bar-assistant":
        services = parsed["services"]
        app = services["bar-assistant"]["environment"]
        assert app["MEILISEARCH_KEY"] == services["meilisearch"]["environment"]["MEILI_MASTER_KEY"]
        assert app["APP_URL"] == services["salt-rim"]["environment"]["API_URL"] == EXAMPLES["BAR_ASSISTANT_URL"] + "/bar"
        assert services["salt-rim"]["environment"]["MEILISEARCH_URL"] == EXAMPLES["BAR_ASSISTANT_URL"] + "/search"
        assert {name for name, service in services.items() if service.get("ports")} == {"web"}
    elif slug == "linkace":
        services = parsed["services"]
        app = services["app"]["environment"]
        assert app["DB_PASSWORD"] == services["db"]["environment"]["MARIADB_PASSWORD"]
        assert app["REDIS_PASSWORD"] == services["redis"]["environment"]["REDISCLI_AUTH"]
        assert app["MEILISEARCH_KEY"] == services["meilisearch"]["environment"]["MEILI_MASTER_KEY"]
    elif slug == "languagetool":
        env = parsed["services"]["languagetool"]["environment"]
        assert env["JAVA_XMX"] == "1g"
        assert "Java_Xmx" not in env
    elif slug == "olivetin":
        config = yaml.safe_load(parsed["configs"]["olivetin-config"]["content"])
        assert config["actions"][0]["shell"] == "date -u"
    elif slug == "phpipam":
        services = parsed["services"]
        for name in ["web", "cron"]:
            assert services[name]["environment"]["IPAM_DATABASE_PASS"] == services["db"]["environment"]["MARIADB_PASSWORD"]
            assert {"NET_ADMIN", "NET_RAW"} <= set(services[name]["cap_add"])
    elif slug == "chatwoot":
        services = parsed["services"]
        assert services["web"]["environment"] == services["worker"]["environment"] == services["prepare"]["environment"]
        env = services["web"]["environment"]
        assert env["POSTGRES_PASSWORD"] == services["db"]["environment"]["POSTGRES_PASSWORD"]
        assert env["REDIS_PASSWORD"] == services["redis"]["environment"]["REDISCLI_AUTH"]
        assert services["prepare"]["command"] == ["bundle", "exec", "rails", "db:chatwoot_prepare"]
        for name in ["web", "worker"]:
            assert services[name]["depends_on"]["prepare"]["condition"] == "service_completed_successfully"
            assert services[name]["volumes"] == services["prepare"]["volumes"]
    elif slug == "glpi":
        services = parsed["services"]
        assert services["glpi"]["environment"]["GLPI_DB_PASSWORD"] == services["db"]["environment"]["MARIADB_PASSWORD"]
        assert services["glpi"]["environment"]["GLPI_CRONTAB_ENABLED"] == "true"
    elif slug == "typebot":
        services = parsed["services"]
        env = services["builder"]["environment"]
        assert env == services["viewer"]["environment"]
        assert services["db"]["environment"]["POSTGRES_PASSWORD"] in env["DATABASE_URL"]
        assert services["redis"]["environment"]["REDISCLI_AUTH"] in env["REDIS_URL"]
        assert len(env["ENCRYPTION_SECRET"]) == 32
        assert services["viewer"]["depends_on"]["builder"]["condition"] == "service_healthy"
        assert env["NEXTAUTH_URL"] == "https://forms.example.com"
        assert env["NEXT_PUBLIC_VIEWER_URL"] == EXAMPLES["NEXT_PUBLIC_VIEWER_URL"]
        assert "Functional Source License" in (ROOT / "stacks/typebot/LICENSE.upstream").read_text(encoding="utf-8")
    elif slug == "erpnext":
        services = parsed["services"]
        config_env = services["configurator"]["environment"]
        password = services["redis-cache"]["environment"]["REDISCLI_AUTH"]
        assert password == services["redis-queue"]["environment"]["REDISCLI_AUTH"]
        assert f":{password}@redis-cache:" in config_env["FRAPPE_REDIS_CACHE"]
        assert f":{password}@redis-queue:" in config_env["FRAPPE_REDIS_QUEUE"]
        site_env = services["create-site"]["environment"]
        assert site_env["DB_ROOT_PASSWORD"] == services["db"]["environment"]["MARIADB_ROOT_PASSWORD"]
        assert services["create-site"]["depends_on"]["configurator"]["condition"] == "service_completed_successfully"
        script = services["create-site"]["command"][0].replace("$$", "$")
        assert '.dockyard-initialized' in script
        assert '--admin-password "${ERPNEXT_ADMIN_PASSWORD}"' in script
        assert site_env["ERPNEXT_ADMIN_PASSWORD"] not in script
        for name in ["backend", "websocket", "queue-short", "queue-long", "scheduler"]:
            assert services[name]["depends_on"]["create-site"]["condition"] == "service_completed_successfully"
            assert services[name]["volumes"] == services["create-site"]["volumes"]
        assert {name for name, service in services.items() if service.get("ports")} == {"frontend"}
    elif slug == "mediamtx":
        config = yaml.safe_load(parsed["configs"]["mediamtx-config"]["content"])
        publisher, viewer = config["authInternalUsers"]
        assert publisher["pass"] == env_for(additions[slug])["MEDIAMTX_PUBLISH_PASSWORD"]
        assert viewer["pass"] == env_for(additions[slug])["MEDIAMTX_READ_PASSWORD"]
        assert {permission["action"] for permission in publisher["permissions"]} == {"publish"}
        assert {permission["action"] for permission in viewer["permissions"]} == {"read", "playback"}
        assert config["api"] is False and config["rtspTransports"] == ["tcp"]
        assert config["webrtcAdditionalHosts"] == [EXAMPLES["MEDIAMTX_PUBLIC_HOST"]]
    elif slug == "gamevault":
        services = parsed["services"]
        assert services["gamevault"]["environment"]["DB_PASSWORD"] == services["db"]["environment"]["POSTGRES_PASSWORD"]
        assert services["gamevault"]["environment"]["SERVER_ADMIN_USERNAME"] == EXAMPLES["SERVER_ADMIN_USERNAME"]
    elif slug == "borgmatic":
        services = parsed["services"]
        assert not any(service.get("ports") for service in services.values())
        assert services["init"]["command"] == ["borgmatic", "repo-create", "--encryption", "repokey-blake2"]
        assert services["init"]["environment"]["CRON"] == "false"
        assert services["borgmatic"]["depends_on"]["init"]["condition"] == "service_completed_successfully"
        for service in services.values():
            source = next(volume for volume in service["volumes"] if volume["target"] == "/mnt/source")
            assert source["read_only"] is True
        config = yaml.safe_load(parsed["configs"]["borgmatic-config"]["content"])
        assert config["source_directories"] == ["/mnt/source"]
    elif slug == "zitadel":
        services = parsed["services"]
        api = services["zitadel"]
        assert api["command"] == ["start-from-init", "--masterkeyFromEnv"]
        assert len(api["environment"]["ZITADEL_MASTERKEY"]) == 32
        assert services["db"]["environment"]["POSTGRES_PASSWORD"] in api["environment"]["ZITADEL_DATABASE_POSTGRES_DSN"]
        assert api["environment"]["ZITADEL_FIRSTINSTANCE_ORG_HUMAN_EMAIL_ADDRESS"] == EXAMPLES["ZITADEL_ADMIN_EMAIL"]
        login = services["login"]
        assert login["environment"]["ZITADEL_SERVICE_USER_TOKEN_FILE"] == api["environment"]["ZITADEL_FIRSTINSTANCE_LOGINCLIENTPATPATH"]
        assert login["volumes"][0]["source"] == api["volumes"][0]["source"]
        assert login["volumes"][0]["read_only"] is True
        assert "reverse_proxy h2c://zitadel:8080" in parsed["configs"]["web"]["content"]
        assert "header_up X-Forwarded-Proto https" in parsed["configs"]["web"]["content"]
        assert {name for name, service in services.items() if service.get("ports")} == {"web"}
    elif slug == "profilarr":
        services = parsed["services"]
        assert services["profilarr"]["environment"]["PARSER_HOST"] == "parser"
        assert not services["parser"].get("ports")
    elif slug == "garage":
        app = parsed["services"]["garage"]
        config = tomllib.loads(parsed["configs"]["garage-config"]["content"])
        assert app["command"] == ["/garage", "server", "--single-node", "--default-bucket"]
        assert config["replication_factor"] == 1
        assert app["environment"]["GARAGE_DEFAULT_ACCESS_KEY"] == EXAMPLES["GARAGE_DEFAULT_ACCESS_KEY"]
        assert app["ports"][0]["host_ip"] == "127.0.0.1"
    elif slug == "seaweedfs":
        config = json.loads(parsed["configs"]["s3-config"]["content"])
        credentials = config["identities"][0]["credentials"][0]
        assert credentials["accessKey"] == env_for(additions[slug])["S3_ACCESS_KEY_ID"]
        assert credentials["secretKey"] == env_for(additions[slug])["S3_SECRET_ACCESS_KEY"]
        filer = tomllib.loads(parsed["configs"]["filer-config"]["content"])
        assert filer["leveldb2"] == {"enabled": True, "dir": "/data/filerldb2"}
        assert [p["target"] for p in parsed["services"]["seaweedfs"]["ports"]] == [8333]
    elif slug == "zot":
        services = parsed["services"]
        config = json.loads(parsed["configs"]["zot-config"]["content"])
        assert config["http"]["auth"]["htpasswd"]["path"] == "/auth/htpasswd"
        assert services["zot"]["depends_on"]["auth-init"]["condition"] == "service_completed_successfully"
        script = services["auth-init"]["command"][0].replace("$$", "$")
        assert '"$ZOT_PASSWORD"' in script
        assert env_for(additions[slug])["ZOT_PASSWORD"] not in script
        assert not services["auth-init"].get("ports")
    elif slug == "openbao":
        app = parsed["services"]["openbao"]
        config = json.loads(app["environment"]["BAO_LOCAL_CONFIG"])
        assert app["command"] == ["server"]
        assert config["storage"] == {"file": {"path": "/openbao/file"}}
        assert config["disable_mlock"] is True
        assert "BAO_DEV_ROOT_TOKEN_ID" not in app["environment"]
        assert app["ports"][0]["host_ip"] == "127.0.0.1"
        assert not app.get("cap_add")
    elif slug == "blocky":
        config = yaml.safe_load(parsed["configs"]["blocky-config"]["content"])
        assert config["blocking"]["clientGroupsBlock"]["default"] == ["ads"]
        ports = parsed["services"]["blocky"]["ports"]
        assert {p["protocol"] for p in ports if p["target"] == 53} == {"tcp", "udp"}
        assert all(p["host_ip"] == "127.0.0.1" for p in ports)
    elif slug == "nodebb":
        services = parsed["services"]
        config = json.loads(parsed["configs"]["nodebb-setup"]["content"])
        assert config["defaults"]["postgres"]["password"] == services["db"]["environment"]["POSTGRES_PASSWORD"]
        assert not services["db"].get("ports")
        assert {v["target"] for v in services["nodebb"]["volumes"]} >= {"/opt/config", "/usr/src/app/public/uploads", "/usr/src/app/node_modules"}
    elif slug == "etherpad":
        services = parsed["services"]
        app = services["etherpad"]["environment"]
        assert app["DB_PASS"] == services["db"]["environment"]["POSTGRES_PASSWORD"]
        assert app["REQUIRE_AUTHENTICATION"] == "true"
        assert app["AUTHENTICATION_METHOD"] == "apikey"
        assert any(v["target"] == "/opt/etherpad-lite/var" for v in services["etherpad"]["volumes"])
    elif slug == "bytebase":
        app = parsed["services"]["bytebase"]
        assert app["init"] is True
        assert any(v["target"] == "/var/opt/bytebase" for v in app["volumes"])
    elif slug == "convex":
        services = parsed["services"]
        assert services["dashboard"]["environment"]["NEXT_PUBLIC_DEPLOYMENT_URL"] == services["backend"]["environment"]["CONVEX_CLOUD_ORIGIN"]
        assert services["dashboard"]["depends_on"]["backend"]["condition"] == "service_healthy"
        assert all(p["host_ip"] == "127.0.0.1" for s in services.values() for p in s.get("ports", []))
    elif slug == "shoko-server":
        app = parsed["services"]["shoko"]
        mount = next(v for v in app["volumes"] if v["target"] == "/mnt/anime")
        assert mount["type"] == "bind" and mount["read_only"] is True
        assert_bind_refuses_to_create_host_path(mount, compose.read_text(encoding="utf-8"))
        assert mcp_results[slug]["plan"]["ready"] is False
        assert mcp_results[slug]["approved"]["ready"] is True
    elif slug == "workout-cool":
        services = parsed["services"]
        app = services["workout"]
        assert ":" + services["db"]["environment"]["POSTGRES_PASSWORD"] + "@db:5432/" in app["environment"]["DATABASE_URL"]
        assert app["entrypoint"] == ["/bin/sh", "-ec"]
        assert app["command"][0].index("prisma migrate deploy") < app["command"][0].index("exec pnpm start")
        assert app["environment"]["BETTER_AUTH_URL"] == app["environment"]["NEXT_PUBLIC_APP_URL"]
        assert app["environment"]["DEFAULT_BILLING_MODE"] == "DISABLED"
    elif slug == "zulip":
        services = parsed["services"]
        app = services["zulip"]["environment"]
        assert app["SECRETS_postgres_password"] == services["database"]["environment"]["POSTGRES_PASSWORD"]
        assert app["SECRETS_redis_password"] == services["redis"]["environment"]["REDISCLI_AUTH"]
        assert app["SECRETS_rabbitmq_password"] == services["rabbitmq"]["environment"]["RABBITMQ_DEFAULT_PASS"]
        assert app["SECRETS_memcached_password"] == services["memcached"]["environment"]["MEMCACHED_PASSWORD"]
        assert app["SECRETS_email_password"] == env_for(additions[slug])["SMTP_PASSWORD"]
        assert app["TRUST_GATEWAY_IP"] == "true"
        assert {name for name, service in services.items() if service.get("ports")} == {"zulip"}
    elif slug == "cal-diy":
        services = parsed["services"]
        app = services["calcom"]["environment"]
        assert ":" + services["db"]["environment"]["POSTGRES_PASSWORD"] + "@db:5432/" in app["DATABASE_URL"]
        assert app["DATABASE_DIRECT_URL"] == app["DATABASE_URL"]
        assert app["NEXTAUTH_URL"] == app["NEXT_PUBLIC_WEBAPP_URL"] + "/api/auth"
        assert len(app["CALENDSO_ENCRYPTION_KEY"]) == 32
        assert services["calcom"]["platform"] == "linux/amd64"
    elif slug == "wekan":
        services = parsed["services"]
        db = services["db"]["environment"]
        assert db["MONGO_INITDB_ROOT_PASSWORD"] != db["MONGO_APP_PASSWORD"]
        assert "mongodb://wekan:" + db["MONGO_APP_PASSWORD"] + "@db:" in services["wekan"]["environment"]["MONGO_URL"]
        assert services["wekan"]["environment"]["WEKAN_DB"] == "mongodb"
        assert not services["db"].get("ports")
        init = parsed["configs"]["mongo-init"]["content"]
        assert "process.env.MONGO_APP_PASSWORD" in init and "role: 'readWrite'" in init
    elif slug == "lemmy":
        services = parsed["services"]
        config = json.loads(parsed["configs"]["lemmy-config"]["content"])
        assert config["database"]["password"] == services["db"]["environment"]["POSTGRES_PASSWORD"]
        assert config["pictrs"]["api_key"] == services["pictrs"]["environment"]["PICTRS__SERVER__API_KEY"]
        assert config["setup"]["admin_password"] == env_for(additions[slug])["LEMMY_ADMIN_PASSWORD"]
        assert config["hostname"] == services["lemmy-ui"]["environment"]["LEMMY_UI_LEMMY_EXTERNAL_HOST"]
        assert services["pictrs"]["depends_on"]["image-init"]["condition"] == "service_completed_successfully"
        assert {name for name, service in services.items() if service.get("ports")} == {"gateway"}
    elif slug == "lyrion":
        app = parsed["services"]["lyrion"]
        mount = next(v for v in app["volumes"] if v["target"] == "/music")
        assert mount["read_only"] is True
        assert_bind_refuses_to_create_host_path(mount, compose.read_text(encoding="utf-8"))
        assert {p["host_ip"] for p in app["ports"]} == {EXAMPLES["LYRION_BIND_IP"]}
        assert {p["protocol"] for p in app["ports"] if p["target"] == 3483} == {"tcp", "udp"}
    elif slug == "scrypted":
        app = parsed["services"]["scrypted"]
        assert app["network_mode"] == "host" and not app.get("ports")
        assert not any(v["type"] == "bind" for v in app["volumes"])
    elif slug == "opensearch":
        services = parsed["services"]
        init = services["security-init"]
        admin = services["opensearch"]["environment"]["OPENSEARCH_INITIAL_ADMIN_PASSWORD"]
        assert init["environment"]["OPENSEARCH_INITIAL_ADMIN_PASSWORD"] == admin
        assert services["dashboards"]["environment"]["OPENSEARCH_PASSWORD"] == init["environment"]["OS_DASHBOARDS_PASSWORD"] != admin
        assert services["dashboards"]["depends_on"]["security-init"]["condition"] == "service_completed_successfully"
    elif slug == "redpanda":
        services = parsed["services"]
        config = yaml.safe_load(parsed["configs"]["console-config"]["content"])
        broker = services["redpanda"]["environment"]
        assert broker["RP_BOOTSTRAP_USER"] == "admin:" + config["kafka"]["sasl"]["password"]
        assert config["redpanda"]["adminApi"]["authentication"]["basic"]["password"] == config["kafka"]["sasl"]["password"]
        assert yaml.safe_load(parsed["configs"]["redpanda-bootstrap"]["content"])["admin_api_require_auth"] is True
    elif slug == "prefect":
        services = parsed["services"]
        server = services["server"]["environment"]
        assert ":" + services["db"]["environment"]["POSTGRES_PASSWORD"] + "@db:5432/" in server["PREFECT_SERVER_DATABASE_CONNECTION_URL"]
        assert server["PREFECT_REDIS_MESSAGING_PASSWORD"] == services["redis"]["environment"]["REDISCLI_AUTH"]
        assert server["PREFECT_SERVER_API_AUTH_STRING"] == services["worker"]["environment"]["PREFECT_API_AUTH_STRING"]
        assert services["services"]["environment"]["PREFECT_SERVER_DATABASE_CONNECTION_URL"] == server["PREFECT_SERVER_DATABASE_CONNECTION_URL"]
        assert services["worker"]["depends_on"]["server"]["condition"] == "service_healthy"
    elif slug == "temporal":
        services = parsed["services"]
        assert services["schema"]["environment"]["SQL_PASSWORD"] == services["db"]["environment"]["POSTGRES_PASSWORD"] == services["temporal"]["environment"]["POSTGRES_PWD"]
        assert services["temporal"]["depends_on"]["schema"]["condition"] == "service_completed_successfully"
        assert services["ui"]["depends_on"]["namespace"]["condition"] == "service_completed_successfully"
        schema = services["schema"]["command"][0]
        assert schema.index("setup-schema") < schema.index("update-schema")
        assert "temporal temporal_visibility" in schema


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_required_compose_values_cannot_be_silently_omitted(tmp_path, additions):
    for slug, app in additions.items():
        if app["type"] != "compose":
            continue
        text = (ROOT / app["compose"]).read_text(encoding="utf-8")
        # Escaped $${...} belongs to embedded scripts executed inside containers.
        required = set(re.findall(r"(?<!\$)\$\{([A-Z_0-9]+):\?", text))
        assert required or slug in {"myspeed", "olivetin", "libretranslate", "languagetool", "paperless-ai", "fileflows", "dockhand", "zoraxy", "victoriametrics", "kanboard", "owncast", "cleanuparr", "openbao", "blocky", "bytebase", "scrypted", "unpackerr", "invokeai", "cross-seed", "owntracks-recorder", "jaeger", "filebrowser-quantum", "kroki", "vane", "multi-scrobbler", "kokoro-fastapi", "chroma", "bolt-diy", "big-agi", "scriberr", "ebook2audiobook", "moneyprinterturbo", "mistral-rs", "local-deep-research", "pegaprox", "datasette", "open-meteo", "tileserver-gl", "viseron", "fhem", "tasmoadmin", "sipcapture-homer"}, slug
        declared = {spec["name"] for spec in app["env"]}
        assert required <= declared, (slug, required - declared)
        for missing in required:
            values = env_for(app)
            values.pop(missing)
            empty = tmp_path / "empty.env"
            empty.write_text("", encoding="utf-8")
            environment = {key: value for key, value in os.environ.items() if key not in declared}
            environment.update(values)
            result = subprocess.run(COMPOSE + ["--env-file", str(empty), "-f", str(ROOT / app["compose"]), "config"],
                                    capture_output=True, text=True, encoding="utf-8", env=environment, timeout=30)
            assert result.returncode != 0, (slug, missing)
            assert missing in result.stderr


def resolved_stack(tmp_path, additions, slug):
    app = additions[slug]
    empty = tmp_path / "empty.env"
    empty.write_text("", encoding="utf-8")
    declared = {spec["name"] for item in additions.values() for spec in item.get("env", [])}
    environment = {key: value for key, value in os.environ.items() if key not in declared}
    environment.update(env_for(app))
    result = subprocess.run(COMPOSE + ["--env-file", str(empty), "-f", str(ROOT / app["compose"]), "config", "--format", "json"],
                            capture_output=True, text=True, encoding="utf-8", env=environment, timeout=30)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


@pytest.mark.parametrize("slug,warning", [("wud", "docker.sock"), ("photoview", "PHOTOVIEW_PHOTOS_DIR"),
                                          ("docker-mailserver", "DMS_LETSENCRYPT_DIR")])
def test_socket_photo_and_certificate_access_requires_approval(mcp_results, slug, warning):
    result = mcp_results[slug]
    assert result["plan"]["ready"] is False
    assert result["approved"]["ready"] is True
    assert any(warning in item for item in result["plan"]["warnings"])
    assert any(word in result["app"]["description"] for word in ("socket", "MCP approval"))


def test_communication_and_operations_stacks_reuse_private_catalog_databases(additions):
    postgres = additions["postgresql"]["image"]
    mariadb = yaml.safe_load((ROOT / "stacks/glpi/docker-compose.yml").read_text(encoding="utf-8"))["services"]["db"]["image"]
    expected = {"photoview": postgres, "rundeck": postgres, "espocrm": mariadb, "mediawiki": mariadb}
    for slug, image in expected.items():
        database = yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))["services"]["db"]
        assert database["image"] == image, slug
        assert not database.get("ports"), slug
    gramps = yaml.safe_load((ROOT / additions["gramps-web"]["compose"]).read_text(encoding="utf-8"))["services"]
    assert gramps["valkey"]["image"] == additions["valkey"]["image"]
    assert not gramps["valkey"].get("ports")
    rocket = yaml.safe_load((ROOT / additions["rocket-chat"]["compose"]).read_text(encoding="utf-8"))["services"]
    assert not rocket["mongodb"].get("ports")
    assert rocket["rocketchat"]["depends_on"]["mongodb-init"]["condition"] == "service_completed_successfully"
    for slug in ["rocket-chat", "element-web", "radicale", "kanidm", "grafana-loki", "photoview", "gramps-web",
                 "rundeck", "owntracks-recorder", "espocrm", "mediawiki"]:
        services = yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))["services"]
        for service in services.values():
            assert all(port.startswith("127.0.0.1:") for port in service.get("ports", [])), slug
            assert not service.get("privileged")


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
@pytest.mark.parametrize("slug,service,names", [
    ("radicale", "users-init", ["RADICALE_PASSWORD"]),
    ("docker-mailserver", "account-init", ["DMS_ADMIN_PASSWORD"]),
    ("mediawiki", "setup", ["MW_ADMIN_PASSWORD", "DB_PASSWORD"]),
])
def test_first_run_scripts_read_passwords_from_the_environment(tmp_path, additions, slug, service, names):
    parsed = resolved_stack(tmp_path, additions, slug)
    init = parsed["services"][service]
    script = " ".join(init["command"]).replace("$$", "$")
    values = env_for(additions[slug])
    for name in names:
        assert values[name] not in script, name
        assert values[name] in init["environment"].values(), name
    if slug == "radicale":
        assert "os.environ['RADICALE_PASSWORD']" in script and "bcrypt.hashpw" in script
    else:
        assert "$" + names[0] in script
    dependants = [item for item in parsed["services"].values()
                  if item.get("depends_on", {}).get(service, {}).get("condition") == "service_completed_successfully"]
    assert dependants, service


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_inline_configs_point_clients_and_logins_at_template_values(tmp_path, additions):
    element = resolved_stack(tmp_path, additions, "element-web")
    config = json.loads(element["configs"]["element-config"]["content"])
    assert config["default_server_config"]["m.homeserver"] == {
        "base_url": EXAMPLES["ELEMENT_HOMESERVER_URL"], "server_name": EXAMPLES["ELEMENT_SERVER_NAME"]}
    assert config["disable_guests"] is True
    rundeck = resolved_stack(tmp_path, additions, "rundeck")
    realm = rundeck["configs"]["realm"]["content"]
    assert realm.strip() == "admin:" + env_for(additions["rundeck"])["RUNDECK_ADMIN_PASSWORD"] + ",user,admin"
    assert rundeck["services"]["rundeck"]["platform"] == "linux/amd64"
    assert "AMD64" in additions["rundeck"]["description"]
    loki = resolved_stack(tmp_path, additions, "grafana-loki")
    datasource = yaml.safe_load(loki["configs"]["grafana-datasource"]["content"])["datasources"][0]
    assert datasource["url"] == "http://loki:3100" and datasource["type"] == "loki"
    assert yaml.safe_load(loki["configs"]["loki-config"]["content"])["analytics"]["reporting_enabled"] is False
    kanidm = resolved_stack(tmp_path, additions, "kanidm")["services"]
    assert kanidm["cert-init"]["environment"] == kanidm["kanidm"]["environment"]
    assert kanidm["kanidm"]["environment"]["KANIDM_ORIGIN"] == "https://" + EXAMPLES["KANIDM_DOMAIN"]


@pytest.mark.parametrize("slug,warning", [("wg-easy", "cap_add"), ("crowdsec", "CROWDSEC_LOG_DIR"),
                                          ("coder", "docker.sock")])
def test_vpn_log_and_workspace_host_access_requires_approval(mcp_results, slug, warning):
    result = mcp_results[slug]
    assert result["plan"]["ready"] is False
    assert result["approved"]["ready"] is True
    assert any(warning in item for item in result["plan"]["warnings"])
    assert "MCP approval" in result["app"]["description"] or "MCP" in result["app"]["note"]


def test_next_batch_reuses_catalog_services_and_keeps_web_ports_local(additions):
    postgres = additions["postgresql"]["image"]
    valkey = additions["valkey"]["image"]
    mongo = yaml.safe_load((ROOT / additions["rocket-chat"]["compose"]).read_text(encoding="utf-8"))["services"]["mongodb"]["image"]
    stacks = {slug: yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))["services"]
              for slug in ["wg-easy", "crowdsec", "copyparty", "cloudreve", "coder", "onedev", "flagsmith",
                           "apache-kafka", "overleaf", "misskey", "pretix", "inventree", "jaeger", "endurain"]}
    for slug in ["cloudreve", "coder", "onedev", "flagsmith", "misskey", "pretix", "inventree", "endurain"]:
        assert stacks[slug]["db"]["image"] == postgres, slug
        assert not stacks[slug]["db"].get("ports"), slug
    for slug in ["cloudreve", "overleaf", "misskey", "pretix", "inventree"]:
        assert stacks[slug]["valkey"]["image"] == valkey, slug
        assert not stacks[slug]["valkey"].get("ports"), slug
    assert stacks["overleaf"]["mongodb"]["image"] == mongo
    assert not stacks["overleaf"]["mongodb"].get("ports")
    public = {("wg-easy", "${WG_PORT:-51820}:${WG_PORT:-51820}/udp"), ("onedev", "${ONEDEV_SSH_PORT:-6611}:6611")}
    for slug, services in stacks.items():
        for service in services.values():
            assert not service.get("privileged"), slug
            for port in service.get("ports", []):
                assert port.startswith("127.0.0.1:") or (slug, port) in public, (slug, port)
    for slug, service in [("pretix", "pretix"), ("pretix", "setup"), ("pretix", "cron"), ("overleaf", "overleaf")]:
        assert stacks[slug][service]["platform"] == "linux/amd64", (slug, service)
        assert "AMD64" in additions[slug]["description"], slug


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_next_batch_first_run_services_finish_before_applications(tmp_path, additions):
    pretix = resolved_stack(tmp_path, additions, "pretix")["services"]
    script = pretix["setup"]["command"][2]
    values = env_for(additions["pretix"])
    assert values["PRETIX_ADMIN_PASSWORD"] not in script
    assert "os.environ['PRETIX_ADMIN_PASSWORD']" in script and "check_password('admin')" in script
    compile(script, "pretix-setup", "exec")
    for name in ["pretix", "cron"]:
        assert pretix[name]["depends_on"]["setup"]["condition"] == "service_completed_successfully"
    misskey = resolved_stack(tmp_path, additions, "misskey")["services"]
    assert misskey["files-init"]["entrypoint"] == ["chown", "991:991", "/misskey/files"]
    assert misskey["misskey"]["depends_on"]["files-init"]["condition"] == "service_completed_successfully"
    overleaf = resolved_stack(tmp_path, additions, "overleaf")["services"]
    assert "replicaSet=overleaf" in overleaf["overleaf"]["environment"]["OVERLEAF_MONGO_URL"]
    assert overleaf["mongodb"]["command"] == ["--replSet", "overleaf", "--bind_ip_all"]
    assert overleaf["overleaf"]["depends_on"]["mongodb-init"]["condition"] == "service_completed_successfully"
    flagsmith = resolved_stack(tmp_path, additions, "flagsmith")["services"]
    for name in ["flagsmith", "task-processor"]:
        assert flagsmith[name]["depends_on"]["migrate"]["condition"] == "service_completed_successfully"
    assert flagsmith["flagsmith"]["environment"]["ALLOW_REGISTRATION_WITHOUT_INVITE"] == "false"


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_next_batch_inline_configurations_parse_with_template_values(tmp_path, additions):
    import base64
    import configparser
    copyparty = resolved_stack(tmp_path, additions, "copyparty")["configs"]["copyparty-config"]["content"]
    assert "admin: " + env_for(additions["copyparty"])["COPYPARTY_PASSWORD"] in copyparty
    assert "rwmda: admin" in copyparty and "rw: *" not in copyparty
    misskey = yaml.safe_load(resolved_stack(tmp_path, additions, "misskey")["configs"]["misskey-config"]["content"])
    assert misskey["url"] == EXAMPLES["MK_URL"]
    assert misskey["db"]["pass"] == EXAMPLES["POSTGRES_PASSWORD"]
    assert misskey["setupPassword"] == env_for(additions["misskey"])["MK_SETUP_PASSWORD"]
    assert misskey["redis"]["host"] == "valkey"
    pretix = configparser.ConfigParser()
    pretix.read_string(resolved_stack(tmp_path, additions, "pretix")["configs"]["pretix-config"]["content"])
    assert pretix["pretix"]["url"] == EXAMPLES["PRETIX_URL"]
    assert pretix["database"]["password"] == EXAMPLES["POSTGRES_PASSWORD"]
    assert pretix["mail"]["from"] == EXAMPLES["PRETIX_MAIL_FROM"]
    jaeger = yaml.safe_load(resolved_stack(tmp_path, additions, "jaeger")["configs"]["jaeger-config"]["content"])
    assert jaeger["extensions"]["jaeger_storage"]["backends"]["badger_store"]["badger"]["ttl"]["spans"] == "168h"
    assert jaeger["receivers"]["otlp"]["protocols"]["grpc"]["endpoint"] == "0.0.0.0:4317"
    assert jaeger["extensions"]["jaeger_query"]["http"]["endpoint"] == "0.0.0.0:16686"
    crowdsec = yaml.safe_load(resolved_stack(tmp_path, additions, "crowdsec")["configs"]["acquisition"]["content"])
    assert crowdsec["labels"]["type"] == "syslog"
    assert all(name.startswith("/var/log/host/") for name in crowdsec["filenames"])
    caddy = resolved_stack(tmp_path, additions, "inventree")["configs"]["caddyfile"]["content"]
    assert "auto_https off" in caddy and "forward_auth server:8000" in caddy
    kafka = resolved_stack(tmp_path, additions, "apache-kafka")["services"]["kafka"]["environment"]
    assert len(base64.urlsafe_b64decode(kafka["CLUSTER_ID"] + "==")) == 16
    assert kafka["KAFKA_ADVERTISED_LISTENERS"] == "PLAINTEXT://kafka:19092,PLAINTEXT_HOST://localhost:9092"


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_filebrowser_quantum_gives_the_files_volume_to_its_user_and_keeps_ui_passwords(tmp_path, additions):
    services = resolved_stack(tmp_path, additions, "filebrowser-quantum")["services"]
    init, app = services["files-init"], services["filebrowser"]
    # The image ships /srv as root:root while the server runs as UID 1000, so uploads need this job.
    assert init["user"] == "0:0"
    assert init["entrypoint"] == ["chown", "1000:1000", "/srv"]
    assert init["image"] == app["image"]
    assert not init.get("ports")
    assert app["depends_on"]["files-init"]["condition"] == "service_completed_successfully"
    mounts = {volume["target"]: volume["source"] for volume in app["volumes"]}
    assert mounts == {"/srv": "files", "/home/filebrowser/data": "data"}
    assert {volume["target"]: volume["source"] for volume in init["volumes"]} == {"/srv": "files"}
    assert [(port["host_ip"], port["target"]) for port in app["ports"]] == [("127.0.0.1", 80)]
    # While set, FILEBROWSER_ADMIN_PASSWORD resets the admin password at every start.
    assert "FILEBROWSER_ADMIN_PASSWORD" not in (app.get("environment") or {})
    assert "Generated initial admin password" in additions["filebrowser-quantum"]["note"]


@pytest.mark.parametrize("slug,warning", [("gluetun", "cap_add"), ("gluetun", "devices"),
                                          ("pigallery2", "PIGALLERY2_PHOTOS_DIR")])
def test_vpn_tunnel_and_photo_directory_access_requires_approval(mcp_results, slug, warning):
    result = mcp_results[slug]
    assert result["plan"]["ready"] is False
    assert result["approved"]["ready"] is True
    assert any(warning in item for item in result["plan"]["warnings"])
    assert "MCP approval" in result["app"]["description"]


def test_gluetun_batch_reuses_catalog_services_and_keeps_web_ports_local(additions):
    postgres = additions["postgresql"]["image"]
    valkey = additions["valkey"]["image"]
    mariadb = yaml.safe_load((ROOT / "stacks/glpi/docker-compose.yml").read_text(encoding="utf-8"))["services"]["db"]["image"]
    mongo = yaml.safe_load((ROOT / additions["rocket-chat"]["compose"]).read_text(encoding="utf-8"))["services"]["mongodb"]["image"]
    silo = yaml.safe_load((ROOT / additions["ente-photos"]["compose"]).read_text(encoding="utf-8"))["services"]["storage"]["image"]
    slugs = ["gluetun", "coturn", "warpgate", "graylog", "kener", "psono", "langfuse", "kroki", "vane", "azuracast",
             "go2rtc", "pigallery2", "pelican-panel", "akaunting", "tuwunel", "hortusfox"]
    stacks = {slug: yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))["services"]
              for slug in slugs}
    expected = {("psono", "db"): postgres, ("langfuse", "db"): postgres, ("akaunting", "db"): mariadb,
                ("hortusfox", "db"): mariadb, ("graylog", "mongodb"): mongo, ("kener", "valkey"): valkey,
                ("langfuse", "valkey"): valkey, ("langfuse", "storage"): silo, ("langfuse", "storage-init"): silo}
    for (slug, service), image in expected.items():
        assert stacks[slug][service]["image"] == image, (slug, service)
    public = {
        ("coturn", "3478:3478/tcp"), ("coturn", "3478:3478/udp"), ("coturn", "49160-49200:49160-49200/udp"),
        ("warpgate", "${WARPGATE_SSH_PORT:-2222}:2222"),
        ("graylog", "${GRAYLOG_SYSLOG_PORT:-5140}:5140/tcp"), ("graylog", "${GRAYLOG_SYSLOG_PORT:-5140}:5140/udp"),
        ("graylog", "${GRAYLOG_GELF_PORT:-12201}:12201/tcp"), ("graylog", "${GRAYLOG_GELF_PORT:-12201}:12201/udp"),
        ("azuracast", "8000-8049:8000-8049/tcp"),
        ("go2rtc", "${GO2RTC_RTSP_PORT:-8554}:8554/tcp"), ("go2rtc", "8555:8555/tcp"), ("go2rtc", "8555:8555/udp"),
    }
    published = set()
    for slug, services in stacks.items():
        for name, service in services.items():
            assert not service.get("privileged"), slug
            assert service["restart"] in {"unless-stopped", "no"}, (slug, name)
            for port in service.get("ports", []):
                published.add((slug, port))
                assert port.startswith("127.0.0.1:") or (slug, port) in public, (slug, port)
    assert public <= published
    for slug, service in [("psono", "db"), ("langfuse", "db"), ("langfuse", "clickhouse"), ("langfuse", "storage"),
                          ("akaunting", "db"), ("hortusfox", "db"), ("graylog", "mongodb"), ("graylog", "datanode")]:
        assert not stacks[slug][service].get("ports"), (slug, service)
    assert {name for name, service in stacks["gluetun"].items() if service.get("cap_add") or service.get("devices")} == {"gluetun"}
    assert not any(service.get("cap_add") or service.get("devices")
                   for slug, services in stacks.items() if slug != "gluetun" for service in services.values())


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_gluetun_batch_first_run_jobs_finish_before_applications(tmp_path, additions):
    warpgate = resolved_stack(tmp_path, additions, "warpgate")["services"]
    setup = warpgate["setup"]
    assert setup["restart"] == "no" and setup["image"] == warpgate["warpgate"]["image"]
    command = setup["command"]
    assert command[0] == "unattended-setup"
    assert command[command.index("--if-config-exists") + 1] == "skip"
    assert command[command.index("--external-host") + 1] == EXAMPLES["WARPGATE_EXTERNAL_HOST"]
    assert env_for(additions["warpgate"])["WARPGATE_ADMIN_PASSWORD"] not in command
    assert warpgate["warpgate"]["depends_on"]["setup"]["condition"] == "service_completed_successfully"
    ports = {port["target"]: port for port in warpgate["warpgate"]["ports"]}
    assert (ports[8888]["host_ip"], ports[8888]["published"]) == ("127.0.0.1", "8443")
    assert "host_ip" not in ports[2222] and ports[2222]["published"] == "2222"

    psono = resolved_stack(tmp_path, additions, "psono")["services"]
    values = env_for(additions["psono"])
    script = psono["setup"]["command"][0].replace("$$", "$")
    assert values["PSONO_ADMIN_PASSWORD"] not in script and values["POSTGRES_PASSWORD"] not in script
    assert '"$SETUP_ADMIN_PASSWORD"' in script
    assert script.index("generateserverkeys.py") < script.index("manage.py migrate") < script.index("manage.py createuser")
    # The generated admin recovery data must not be written into the shared settings file.
    assert "PRIVATE_KEY|PUBLIC_KEY):" in script and "settings.yaml.new" in script
    assert psono["setup"]["environment"]["SETUP_ADMIN_USERNAME"] == "admin@" + EXAMPLES["PSONO_USER_DOMAIN"]
    assert psono["psono"]["depends_on"]["setup"]["condition"] == "service_completed_successfully"
    assert psono["setup"]["depends_on"]["db"]["condition"] == "service_healthy"
    for name in ["PSONO_DATABASE_URL", "PSONO_HOST_URL", "PSONO_ALLOWED_DOMAINS", "PSONO_ALLOW_REGISTRATION"]:
        assert psono["setup"]["environment"][name] == psono["psono"]["environment"][name], name
    assert ":" + values["POSTGRES_PASSWORD"] + "@db:5432/psono" in psono["psono"]["environment"]["PSONO_DATABASE_URL"]
    assert json.loads(psono["psono"]["environment"]["PSONO_ALLOWED_DOMAINS"]) == [EXAMPLES["PSONO_USER_DOMAIN"]]
    for name in ["PSONO_WEBCLIENT_CONFIG_JSON", "PSONO_PORTAL_CONFIG_JSON"]:
        client = json.loads(psono["psono"]["environment"][name])
        assert client["backend_servers"][0]["url"] == EXAMPLES["PSONO_URL"] + "/server"
        assert client["allow_registration"] is False and client["allow_custom_server"] is False
    assert {volume["target"] for volume in psono["setup"]["volumes"]} == {"/root/.psono_server"}

    akaunting = resolved_stack(tmp_path, additions, "akaunting")["services"]
    values = env_for(additions["akaunting"])
    script = akaunting["setup"]["command"][0].replace("$$", "$")
    assert values["AKAUNTING_ADMIN_PASSWORD"] not in script and values["DB_PASSWORD"] not in script
    assert script.index("APP_INSTALLED=true") < script.index("php artisan install")
    assert '--admin-password="$ADMIN_PASSWORD"' in script
    assert akaunting["setup"]["environment"]["DB_PASSWORD"] == akaunting["db"]["environment"]["MARIADB_PASSWORD"]
    assert akaunting["akaunting"]["environment"]["DB_PASSWORD"] == akaunting["db"]["environment"]["MARIADB_PASSWORD"]
    assert "ADMIN_PASSWORD" not in akaunting["akaunting"]["environment"]
    assert akaunting["akaunting"]["depends_on"]["setup"]["condition"] == "service_completed_successfully"

    langfuse = resolved_stack(tmp_path, additions, "langfuse")["services"]
    values = env_for(additions["langfuse"])
    for name in ["langfuse-web", "langfuse-worker"]:
        environment = langfuse[name]["environment"]
        assert langfuse[name]["depends_on"]["storage-init"]["condition"] == "service_completed_successfully"
        assert ":" + langfuse["db"]["environment"]["POSTGRES_PASSWORD"] + "@db:5432/langfuse" in environment["DATABASE_URL"]
        assert environment["CLICKHOUSE_PASSWORD"] == langfuse["clickhouse"]["environment"]["CLICKHOUSE_PASSWORD"]
        assert environment["REDIS_AUTH"] == langfuse["valkey"]["environment"]["REDISCLI_AUTH"]
        assert environment["LANGFUSE_S3_EVENT_UPLOAD_SECRET_ACCESS_KEY"] == langfuse["storage"]["environment"]["MINIO_ROOT_PASSWORD"]
        assert environment["LANGFUSE_S3_EVENT_UPLOAD_ACCESS_KEY_ID"] == langfuse["storage"]["environment"]["MINIO_ROOT_USER"]
        assert re.fullmatch(r"[0-9a-f]{64}", environment["ENCRYPTION_KEY"])
        assert environment["TELEMETRY_ENABLED"] == "false"
    web = langfuse["langfuse-web"]["environment"]
    assert web["AUTH_DISABLE_SIGNUP"] == "true"
    assert web["LANGFUSE_INIT_USER_EMAIL"] == EXAMPLES["LANGFUSE_ADMIN_EMAIL"]
    assert "LANGFUSE_INIT_USER_PASSWORD" not in langfuse["langfuse-worker"]["environment"]
    assert "mc mb --ignore-existing local/langfuse" in langfuse["storage-init"]["command"][0]
    assert values["LANGFUSE_S3_SECRET_KEY"] not in langfuse["storage-init"]["command"][0]

    kener = resolved_stack(tmp_path, additions, "kener")["services"]
    assert kener["kener"]["environment"]["REDIS_URL"] == "redis://:" + kener["valkey"]["environment"]["REDISCLI_AUTH"] + "@valkey:6379"
    assert kener["kener"]["environment"]["ORIGIN"] == EXAMPLES["KENER_ORIGIN"]

    hortusfox = resolved_stack(tmp_path, additions, "hortusfox")["services"]
    assert hortusfox["app"]["environment"]["DB_PASSWORD"] == hortusfox["db"]["environment"]["MARIADB_PASSWORD"]
    assert hortusfox["app"]["environment"]["DB_USERNAME"] == hortusfox["db"]["environment"]["MARIADB_USER"]
    assert hortusfox["app"]["depends_on"]["db"]["condition"] == "service_healthy"

    graylog = resolved_stack(tmp_path, additions, "graylog")["services"]
    assert graylog["datanode"]["environment"]["GRAYLOG_DATANODE_PASSWORD_SECRET"] == graylog["graylog"]["environment"]["GRAYLOG_PASSWORD_SECRET"]
    assert graylog["datanode"]["environment"]["GRAYLOG_DATANODE_MONGODB_URI"] == graylog["graylog"]["environment"]["GRAYLOG_MONGODB_URI"]
    assert graylog["datanode"]["ulimits"]["memlock"] == {"soft": -1, "hard": -1}
    assert "vm.max_map_count=262144" in additions["graylog"]["note"]

    tuwunel = resolved_stack(tmp_path, additions, "tuwunel")["services"]["tuwunel"]
    assert tuwunel["environment"]["TUWUNEL_SERVER_NAME"] == EXAMPLES["TUWUNEL_SERVER_NAME"]
    assert tuwunel["environment"]["TUWUNEL_REGISTRATION__TOKEN"] == env_for(additions["tuwunel"])["TUWUNEL_REGISTRATION_TOKEN"]
    assert tuwunel["environment"]["TUWUNEL_DATABASE_PATH"] == tuwunel["volumes"][0]["target"]


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_gluetun_batch_inline_configurations_parse_with_template_values(tmp_path, additions):
    coturn = resolved_stack(tmp_path, additions, "coturn")
    lines = coturn["configs"]["coturn-config"]["content"].splitlines()
    settings = dict(line.split("=", 1) for line in lines if "=" in line)
    flags = {line for line in lines if "=" not in line}
    assert settings["static-auth-secret"] == env_for(additions["coturn"])["TURN_SECRET"]
    assert settings["realm"] == EXAMPLES["TURN_REALM"]
    assert settings["external-ip"] == EXAMPLES["TURN_EXTERNAL_IP"]
    relay = {(port["published"], port["target"]) for port in coturn["services"]["coturn"]["ports"]
             if port["protocol"] == "udp" and port["target"] != 3478}
    assert relay == {(str(number), number) for number in range(49160, 49201)}
    assert (settings["min-port"], settings["max-port"]) == ("49160", "49200")
    assert {"use-auth-secret", "no-cli", "no-tls", "no-dtls", "no-tcp-relay", "no-multicast-peers"} <= flags
    denied = {line.split("=", 1)[1] for line in lines if line.startswith("denied-peer-ip=")}
    assert {"10.0.0.0-10.255.255.255", "172.16.0.0-172.31.255.255", "192.168.0.0-192.168.255.255",
            "127.0.0.0-127.255.255.255", "169.254.0.0-169.254.255.255", "::1"} <= denied
    assert coturn["services"]["coturn"]["command"] == ["-c", "/etc/coturn/turnserver.conf"]

    go2rtc = resolved_stack(tmp_path, additions, "go2rtc")
    template = yaml.safe_load(go2rtc["configs"]["go2rtc-template"]["content"])
    password = env_for(additions["go2rtc"])["GO2RTC_PASSWORD"]
    assert template["api"] == template["rtsp"] == {"username": "admin", "password": password}
    assert template["webrtc"]["candidates"] == ["stun:8555"]
    # go2rtc saves UI edits to the first config file; the template file overrides it on every start.
    command = go2rtc["services"]["go2rtc"]["command"]
    assert command == ["go2rtc", "-config", "/config/go2rtc.yaml", "-config", "/etc/go2rtc/template.yaml"]
    assert password not in " ".join(command)


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_pigallery2_reads_photos_from_an_existing_host_directory(tmp_path, additions):
    app = resolved_stack(tmp_path, additions, "pigallery2")["services"]["pigallery2"]
    mount = next(volume for volume in app["volumes"] if volume["target"] == "/app/data/images")
    assert mount["type"] == "bind" and mount["read_only"] is True
    assert mount["source"].replace("\\", "/").endswith(EXAMPLES["PIGALLERY2_PHOTOS_DIR"])
    assert_bind_refuses_to_create_host_path(mount, (ROOT / additions["pigallery2"]["compose"]).read_text(encoding="utf-8"))
    assert {volume["source"] for volume in app["volumes"] if volume["type"] == "volume"} == {"config", "db", "tmp"}
    assert "admin / admin" in additions["pigallery2"]["note"]


def test_gluetun_batch_container_templates_keep_first_accounts_private(additions):
    label_studio = {spec["name"]: spec for spec in additions["label-studio"]["env"]}
    assert label_studio["LABEL_STUDIO_DISABLE_SIGNUP_WITHOUT_LINK"]["default"] == "true"
    assert "default" not in label_studio["LABEL_STUDIO_PASSWORD"]
    rstudio = {spec["name"]: spec for spec in additions["rstudio"]["env"]}
    assert "default" not in rstudio["PASSWORD"]
    part_db = {spec["name"]: spec for spec in additions["part-db"]["env"]}
    assert part_db["DATABASE_URL"]["default"].endswith("/var/db/app.db")
    assert "/var/www/html/var/db" in {volume["container"] for volume in additions["part-db"]["volumes"]}
    assert part_db["ALLOW_ATTACHMENT_DOWNLOADS"]["default"] == "0"
    ezbookkeeping = {spec["name"]: spec for spec in additions["ezbookkeeping"]["env"]}
    assert "default" not in ezbookkeeping["EBK_SECURITY_SECRET_KEY"]
    assert "EBK_USER_ENABLE_REGISTER to false" in additions["ezbookkeeping"]["note"]
    for slug in ["label-studio", "rstudio", "ezbookkeeping", "part-db"]:
        assert additions[slug]["type"] == "container" and additions[slug]["restart_policy"] == "unless-stopped"


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_openclaw_runs_the_pinned_image_onboards_once_and_keeps_the_gateway_local(tmp_path, additions):
    app = additions["openclaw"]
    assert "repository" not in app and app["compose"] == "stacks/openclaw/docker-compose.yml"
    lock = json.loads((ROOT / "stacks.lock.json").read_text(encoding="utf-8"))
    assert "openclaw/openclaw" not in lock["repositories"]
    services = resolved_stack(tmp_path, additions, "openclaw")["services"]
    assert set(services) == {"openclaw-init", "openclaw-gateway"}
    for service in services.values():
        assert service["image"] == app["image"]
        assert "build" not in service
        assert {"NET_RAW", "NET_ADMIN"} <= set(service["cap_drop"])
        assert service["environment"]["OPENCLAW_GATEWAY_TOKEN"] == env_for(app)["OPENCLAW_GATEWAY_TOKEN"]
        assert {volume["source"] for volume in service["volumes"]} == {"data", "auth-secrets"}
    init, gateway = services["openclaw-init"], services["openclaw-gateway"]
    assert init["restart"] == "no" and init["entrypoint"] == ["sh", "-c"]
    script = init["command"][0].replace("$$", "$")
    assert script.startswith('[ -s "$OPENCLAW_CONFIG_PATH" ] || exec node dist/index.js onboard --non-interactive')
    assert "--gateway-token-ref-env OPENCLAW_GATEWAY_TOKEN" in script and "--auth-choice skip" in script
    assert env_for(app)["OPENCLAW_GATEWAY_TOKEN"] not in script
    assert gateway["depends_on"]["openclaw-init"]["condition"] == "service_completed_successfully"
    assert gateway["command"][2:5] == ["gateway", "--bind", "lan"]
    [port] = gateway["ports"]
    assert (port["host_ip"], port["target"], port["published"]) == ("127.0.0.1", 18789, "18789")
    assert {spec["name"] for spec in app["env"]} == {"OPENCLAW_GATEWAY_TOKEN", "OPENCLAW_PORT", "TZ"}


def test_portainer_agent_host_control_requires_approval(additions, mcp_results):
    app = additions["portainer-agent"]
    assert app["type"] == "container" and app["image"] == "portainer/agent:2.45.4"
    assert {(volume["bind"], volume["container"]) for volume in app["volumes"]} == {
        ("/var/run/docker.sock", "/var/run/docker.sock"), ("/var/lib/docker/volumes", "/var/lib/docker/volumes"),
        ("/", "/host")}
    assert app["ports"] == ["9001:9001/tcp"]
    assert "default" not in app["env"][0] and app["env"][0]["name"] == "AGENT_SECRET"
    result = mcp_results["portainer-agent"]
    assert result["plan"]["ready"] is False
    assert result["approved"]["ready"] is True
    assert any("docker.sock" in item for item in result["plan"]["warnings"])
    assert any('volume "/" mounts' in item for item in result["plan"]["warnings"])
    assert "MCP approval" in app["description"]
    assert "AGENT_SECRET" in app["note"] and "first Portainer Server" in app["note"]


@pytest.mark.parametrize("slug,warning", [("ersatztv", "ERSATZTV_MEDIA_DIR"), ("keystone", "network_mode")])
def test_media_directory_and_host_network_require_approval(mcp_results, slug, warning):
    result = mcp_results[slug]
    assert result["plan"]["ready"] is False
    assert result["approved"]["ready"] is True
    assert any(warning in item for item in result["plan"]["warnings"])
    assert "MCP approval" in result["app"]["description"]


def test_ersatztv_batch_reuses_catalog_services_and_keeps_web_ports_local(additions):
    postgres = yaml.safe_load((ROOT / "apps/postgresql.yaml").read_text(encoding="utf-8"))["image"]
    mariadb = yaml.safe_load((ROOT / "stacks/glpi/docker-compose.yml").read_text(encoding="utf-8"))["services"]["db"]["image"]
    mongo = yaml.safe_load((ROOT / additions["rocket-chat"]["compose"]).read_text(encoding="utf-8"))["services"]["mongodb"]["image"]
    slugs = ["ersatztv", "multi-scrobbler", "langflow", "kokoro-fastapi", "open-notebook", "growthbook", "chroma",
             "ferretdb", "frps", "oxidized", "signoz", "limesurvey", "keystone"]
    stacks = {slug: yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))["services"]
              for slug in slugs}
    expected = {("langflow", "db"): postgres, ("signoz", "signoz-metastore-postgres-0"): postgres,
                ("limesurvey", "db"): mariadb, ("growthbook", "mongo"): mongo}
    for (slug, service), image in expected.items():
        assert stacks[slug][service]["image"] == image, (slug, service)
    public = {("ersatztv", "${ERSATZTV_PORT:-8409}:8409"), ("frps", "7000:7000/tcp"),
              ("frps", "6000-6010:6000-6010/tcp"), ("frps", "6000-6010:6000-6010/udp"),
              ("signoz", "4317:4317/tcp"), ("signoz", "4318:4318/tcp")}
    for slug, services in stacks.items():
        for name, service in services.items():
            for port in service.get("ports", []):
                assert port.startswith("127.0.0.1:") or (slug, port) in public, (slug, name, port)
    assert stacks["keystone"]["keystone"]["network_mode"] == "host" and "ports" not in stacks["keystone"]["keystone"]
    for slug, service in [("langflow", "db"), ("signoz", "signoz-metastore-postgres-0"), ("limesurvey", "db"),
                          ("growthbook", "mongo"), ("ferretdb", "postgres"), ("open-notebook", "surrealdb")]:
        assert not stacks[slug][service].get("ports"), (slug, service)
    langflow = stacks["langflow"]["langflow"]["environment"]
    assert langflow["LANGFLOW_AUTO_LOGIN"] == "false" and langflow["LANGFLOW_NEW_USER_IS_ACTIVE"] == "false"
    assert stacks["open-notebook"]["surrealdb"]["environment"]["SURREAL_PASS"] == "${SURREAL_PASSWORD:?Set SURREAL_PASSWORD}"
    assert "--pass" not in stacks["open-notebook"]["surrealdb"]["command"]
    assert stacks["ferretdb"]["ferretdb"]["environment"]["FERRETDB_TELEMETRY"] == "disable"


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_ersatztv_reads_media_from_an_existing_host_directory(tmp_path, additions):
    app = resolved_stack(tmp_path, additions, "ersatztv")["services"]["ersatztv"]
    mount = next(volume for volume in app["volumes"] if volume["target"] == "/media")
    assert mount["type"] == "bind" and mount["read_only"] is True
    assert mount["source"].replace("\\", "/").endswith(EXAMPLES["ERSATZTV_MEDIA_DIR"])
    assert_bind_refuses_to_create_host_path(mount, (ROOT / additions["ersatztv"]["compose"]).read_text(encoding="utf-8"))
    assert "no login" in additions["ersatztv"]["note"]


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_ersatztv_batch_first_run_jobs_read_secrets_from_the_environment(tmp_path, additions):
    oxidized = resolved_stack(tmp_path, additions, "oxidized")
    services = oxidized["services"]
    script = services["router-db"]["command"][0].replace("$$", "$")
    password = env_for(additions["oxidized"])["OXIDIZED_PASSWORD"]
    assert password not in script and '"$OXIDIZED_PASSWORD"' in script and '[ -s "$db" ] ||' in script
    assert services["router-db"]["restart"] == "no" and services["router-db"]["user"] == "root"
    assert services["oxidized"]["depends_on"]["router-db"]["condition"] == "service_completed_successfully"
    config = oxidized["configs"]["oxidized-config"]["content"]
    assert "rest: 0.0.0.0:8888" in config and "file: /home/oxidized/.config/oxidized/router.db" in config
    assert password not in config
    limesurvey = resolved_stack(tmp_path, additions, "limesurvey")["services"]
    keys = limesurvey["encryption-keys"]["command"][0].replace("$$", "$")
    assert "[ -s secretboxkey ] ||" in keys and "sodium_crypto_secretbox_keygen()" in keys and "chmod 0400" in keys
    assert limesurvey["limesurvey"]["depends_on"]["encryption-keys"]["condition"] == "service_completed_successfully"
    environment = limesurvey["limesurvey"]["environment"]
    assert {environment[name] for name in environment if name.startswith("ENCRYPT_")} == {
        "/security/keypair", "/security/publickey", "/security/secretkey", "/security/nonce", "/security/secretboxkey"}
    assert any(volume["source"] == "security" and volume.get("read_only") for volume in limesurvey["limesurvey"]["volumes"])
    signoz = resolved_stack(tmp_path, additions, "signoz")
    histogram = signoz["services"]["signoz-telemetrystore-user-scripts"]["command"][0]
    assert "sha256sum -c -" in histogram and histogram.count("sha256sum") == 1
    assert "33997073eb6d82b7be4f27f9fc8ec9e28a395e0f20674d5d54bb2fa28a75488d" in histogram
    assert "e5605ebffa82a450ebbcdf6cf19dad546e1e40d52dbf3e03cfd2d2d5b7394211" in histogram
    for name in ["signoz-signoz-0", "ingester"]:
        assert signoz["services"][name]["depends_on"]["signoz-telemetrystore-migrator"]["condition"] == \
            "service_completed_successfully"
    for name in ["ingester", "opamp", "keeper", "clickhouse", "functions"]:
        assert "$" not in signoz["configs"][name]["content"]
        yaml.safe_load(signoz["configs"][name]["content"])
    hosts = set(signoz["services"])
    clickhouse = yaml.safe_load(signoz["configs"]["clickhouse"]["content"])
    assert clickhouse["zookeeper"]["node"][0]["host"] in hosts
    assert clickhouse["remote_servers"]["cluster"]["shard"][0]["replica"][0]["host"] in hosts
    assert "ws://signoz-signoz-0:4320/" in signoz["configs"]["opamp"]["content"]


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_frps_config_reads_the_token_and_dashboard_password_from_the_environment(tmp_path, additions):
    frps = resolved_stack(tmp_path, additions, "frps")
    config = tomllib.loads(frps["configs"]["frps-config"]["content"])
    assert config["auth"] == {"method": "token", "token": "{{ .Envs.FRPS_AUTH_TOKEN }}"}
    assert config["webServer"]["password"] == "{{ .Envs.FRPS_DASHBOARD_PASSWORD }}"
    assert config["allowPorts"] == [{"start": 6000, "end": 6010}] and config["bindPort"] == 7000
    values = env_for(additions["frps"])
    assert frps["services"]["frps"]["environment"]["FRPS_AUTH_TOKEN"] == values["FRPS_AUTH_TOKEN"]
    assert values["FRPS_AUTH_TOKEN"] not in frps["configs"]["frps-config"]["content"]
    ports = {(port.get("host_ip"), port["published"], port["target"], port["protocol"])
             for port in frps["services"]["frps"]["ports"]}
    assert ("127.0.0.1", "7500", 7500, "tcp") in ports and (None, "7000", 7000, "tcp") in ports
    assert {(str(n), n, protocol) for n in range(6000, 6011) for protocol in ("tcp", "udp")} <= {
        (published, target, protocol) for _, published, target, protocol in ports}


def test_ersatztv_batch_container_templates_keep_first_accounts_private(additions):
    def env(slug):
        return {spec["name"]: spec for spec in additions[slug].get("env", [])}
    otterwiki = env("otterwiki")
    for name in ["READ_ACCESS", "WRITE_ACCESS", "ATTACHMENT_ACCESS"]:
        assert [item["value"] for item in otterwiki[name]["select"] if item.get("default")] == ["APPROVED"], name
    assert otterwiki["AUTO_APPROVAL"]["default"] == "False"
    sillytavern = env("sillytavern")
    assert sillytavern["SILLYTAVERN_BASICAUTHMODE"]["default"] == "true" and sillytavern["SILLYTAVERN_BASICAUTHMODE"]["preset"]
    assert sillytavern["SILLYTAVERN_WHITELISTMODE"]["default"] == "false"
    for slug, name in [("sillytavern", "SILLYTAVERN_BASICAUTHUSER_PASSWORD"), ("ejabberd", "REGISTER_ADMIN_PASSWORD"),
                       ("palworld", "SERVER_PASSWORD"), ("palworld", "ADMIN_PASSWORD")]:
        assert "default" not in env(slug)[name], (slug, name)
    assert additions["ejabberd"]["ports"][0] == "5443:5443/tcp"
    assert "/opt/ejabberd/database" in {volume["container"] for volume in additions["ejabberd"]["volumes"]}
    assert additions["palworld"]["ports"] == ["8211:8211/udp", "27015:27015/udp"]
    assert additions["nexus-repository"]["volumes"] == [{"container": "/nexus-data"}]
    assert "admin.password" in additions["nexus-repository"]["note"]
    for slug in ["erugo", "nginx-ui", "otterwiki"]:
        assert "first" in additions[slug]["note"], slug
    for slug in ["ejabberd", "otterwiki", "sillytavern", "nexus-repository", "nginx-ui", "enclosed", "erugo", "palworld"]:
        assert additions[slug]["type"] == "container" and additions[slug]["restart_policy"] == "unless-stopped"


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_agent_servers_require_passwords_and_listen_on_loopback(tmp_path, additions):
    hermes = resolved_stack(tmp_path, additions, "hermes-agent")["services"]["hermes"]
    values = env_for(additions["hermes-agent"])
    assert hermes["command"] == ["gateway", "run"]
    assert hermes["environment"]["HERMES_DASHBOARD"] == "1"
    assert hermes["environment"]["HERMES_DASHBOARD_BASIC_AUTH_PASSWORD"] == values["HERMES_DASHBOARD_PASSWORD"]
    assert hermes["environment"]["HERMES_DASHBOARD_BASIC_AUTH_SECRET"] == values["HERMES_DASHBOARD_SECRET"]
    assert "API_SERVER_ENABLED" not in hermes["environment"]
    opencode = resolved_stack(tmp_path, additions, "opencode")["services"]["opencode"]
    assert opencode["command"] == ["serve", "--hostname", "0.0.0.0", "--port", "4096"]
    assert opencode["environment"]["OPENCODE_SERVER_PASSWORD"] == env_for(additions["opencode"])["OPENCODE_SERVER_PASSWORD"]
    assert opencode["working_dir"] == "/workspace"
    for service, target in [(hermes, 9119), (opencode, 4096)]:
        [port] = service["ports"]
        assert (port["host_ip"], port["target"]) == ("127.0.0.1", target)
    for slug in ["hermes-agent", "opencode"]:
        assert all("default" not in spec for spec in additions[slug]["env"] if "PASSWORD" in spec["name"])


AI_SLUGS = ["openhands", "agent-zero", "skyvern", "bolt-diy", "lobehub", "big-agi", "llama-cpp", "llama-swap", "vllm",
            "whisper-asr-webservice", "scriberr", "ebook2audiobook", "moneyprinterturbo", "subgen", "lingarr", "speaches",
            "ragflow", "kotaemon", "crawl4ai", "mcpo"]


@pytest.mark.parametrize("slug,warning", [("vllm", "deploy reserves host devices"), ("subgen", "SUBGEN_MEDIA_DIR"),
                                          ("lingarr", "LINGARR_MOVIES_DIR"), ("lingarr", "LINGARR_TV_DIR")])
def test_ai_batch_gpu_and_media_directories_require_approval(mcp_results, slug, warning):
    result = mcp_results[slug]
    assert result["plan"]["ready"] is False
    assert result["approved"]["ready"] is True
    assert any(warning in item for item in result["plan"]["warnings"])
    assert "MCP approval" in result["app"]["description"]


def test_ai_batch_reuses_catalog_services_and_keeps_ports_local(additions):
    def image(path, *keys):
        data = yaml.safe_load((ROOT / path).read_text(encoding="utf-8"))
        for key in keys:
            data = data[key]
        return data
    postgres = image("apps/postgresql.yaml", "image")
    valkey = image("apps/valkey.yaml", "image")
    stacks = {slug: yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))["services"]
              for slug in AI_SLUGS}
    expected = {("skyvern", "db"): postgres, ("lobehub", "valkey"): valkey, ("ragflow", "valkey"): valkey,
                ("lobehub", "storage"): image("apps/rustfs.yaml", "image"),
                ("ragflow", "nats"): image("apps/nats.yaml", "image"),
                ("ragflow", "minio"): image("stacks/ente-photos/docker-compose.yml", "services", "storage", "image")}
    for (slug, service), value in expected.items():
        assert stacks[slug][service]["image"] == value, (slug, service)
    for slug, services in stacks.items():
        for name, service in services.items():
            assert "build" not in service and "privileged" not in service, (slug, name)
            assert "/var/run/docker.sock" not in str(service.get("volumes", [])), (slug, name)
            for port in service.get("ports", []):
                assert port.startswith("127.0.0.1:") or (slug, port) == ("subgen", "${SUBGEN_PORT:-9000}:9000"), (slug, port)
    for slug, service in [("skyvern", "db"), ("lobehub", "db"), ("lobehub", "valkey"), ("ragflow", "mysql"),
                          ("ragflow", "es01"), ("ragflow", "minio"), ("ragflow", "valkey"), ("ragflow", "nats")]:
        assert not stacks[slug][service].get("ports"), (slug, service)
    crawler = stacks["crawl4ai"]["crawl4ai"]
    assert crawler["read_only"] is True and crawler["cap_drop"] == ["ALL"] and crawler["user"] == "appuser"
    assert crawler["security_opt"] == ["no-new-privileges:true"]
    assert stacks["vllm"]["vllm"]["deploy"]["resources"]["reservations"]["devices"][0]["capabilities"] == ["gpu"]
    assert "ipc" not in stacks["vllm"]["vllm"] and stacks["vllm"]["vllm"]["shm_size"] == "8gb"
    assert "AGENT_CANVAS_ALLOW_LAN_SESSION_KEY" not in stacks["openhands"]["openhands"]["environment"]
    assert "config:/app/.skyvern:ro" in stacks["skyvern"]["skyvern-ui"]["volumes"]
    assert stacks["skyvern"]["skyvern-ui"]["environment"]["VITE_API_BASE_URL"] == "http://localhost:8000/api/v1"
    for slug in ["bolt-diy", "big-agi", "ebook2audiobook", "moneyprinterturbo"]:
        assert "no login" in additions[slug]["description"], slug


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
@pytest.mark.parametrize("slug,service,name,template", [
    ("openhands", "openhands", "LOCAL_BACKEND_API_KEY", "OPENHANDS_API_KEY"),
    ("agent-zero", "agent-zero", "AUTH_PASSWORD", "AGENT_ZERO_PASSWORD"),
    ("llama-cpp", "llama-cpp", "LLAMA_API_KEY", "LLAMA_CPP_API_KEY"),
    ("llama-swap", "llama-swap", "LLAMA_SWAP_API_KEY", "LLAMA_SWAP_API_KEY"),
    ("vllm", "vllm", "VLLM_API_KEY", "VLLM_API_KEY"),
    ("whisper-asr-webservice", "whisper-asr", "API_KEY", "WHISPER_ASR_API_KEY"),
    ("speaches", "speaches", "API_KEY", "SPEACHES_API_KEY"),
    ("kotaemon", "kotaemon", "KH_FEATURE_USER_MANAGEMENT_PASSWORD", "KOTAEMON_ADMIN_PASSWORD"),
    ("crawl4ai", "crawl4ai", "CRAWL4AI_API_TOKEN", "CRAWL4AI_API_TOKEN"),
    ("mcpo", "mcpo", "MCPO_API_KEY", "MCPO_API_KEY"),
])
def test_ai_servers_require_keys_from_the_template(tmp_path, additions, slug, service, name, template):
    app = resolved_stack(tmp_path, additions, slug)["services"][service]
    assert app["environment"][name] == env_for(additions[slug])[template]
    spec = next(spec for spec in additions[slug]["env"] if spec["name"] == template)
    assert "default" not in spec
    assert all(port["host_ip"] == "127.0.0.1" for port in app["ports"])


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_ai_batch_seeds_editable_configs_once_and_keeps_keys_out_of_them(tmp_path, additions):
    swap = resolved_stack(tmp_path, additions, "llama-swap")
    services = swap["services"]
    assert services["llama-swap"]["entrypoint"][:3] == ["/app/llama-swap", "-config", "/config/config.yaml"]
    assert "-watch-config" in services["llama-swap"]["entrypoint"]
    assert services["llama-swap"]["healthcheck"]["test"][-1] == "http://127.0.0.1:8080/health"
    config = yaml.safe_load(swap["configs"]["default-config"]["content"].replace("$$", "$"))
    assert config["apiKeys"] == ["${env.LLAMA_SWAP_API_KEY}"]
    assert all("--port ${PORT}" in model["cmd"] for model in config["models"].values())
    mcpo = resolved_stack(tmp_path, additions, "mcpo")
    servers = json.loads(mcpo["configs"]["default-config"]["content"])["mcpServers"]
    assert all(any(re.fullmatch(r"[\w.-]+==[\w.]+", arg) for arg in server["args"]) for server in servers.values())
    assert "--strict-auth" in mcpo["services"]["mcpo"]["command"]
    for stack, main, target in [(swap, "llama-swap", "/config/config.yaml"), (mcpo, "mcpo", "/home/mcpo/.mcpo/config.json")]:
        init = stack["services"]["config-init"]
        assert init["restart"] == "no"
        assert init["command"][0].startswith(f"[ -s {target} ] || cp ")
        assert stack["services"][main]["depends_on"]["config-init"]["condition"] == "service_completed_successfully"


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_ai_batch_applications_use_the_credentials_of_their_bundled_services(tmp_path, additions):
    ragflow = resolved_stack(tmp_path, additions, "ragflow")["services"]
    app = ragflow["ragflow"]["environment"]
    assert app["MYSQL_PASSWORD"] == ragflow["mysql"]["environment"]["MYSQL_ROOT_PASSWORD"]
    assert app["ELASTIC_PASSWORD"] == ragflow["es01"]["environment"]["ELASTIC_PASSWORD"]
    assert (app["MINIO_USER"], app["MINIO_PASSWORD"]) == (ragflow["minio"]["environment"]["MINIO_ROOT_USER"],
                                                          ragflow["minio"]["environment"]["MINIO_ROOT_PASSWORD"])
    assert app["REDIS_PASSWORD"] == ragflow["valkey"]["environment"]["REDISCLI_AUTH"]
    assert (app["KVROCKS_HOST"], app["NATS_HOST"], app["HF_ENDPOINT"]) == ("valkey", "nats", "https://huggingface.co")
    assert ragflow["ragflow"]["depends_on"]["nats"]["condition"] == "service_healthy"
    assert "-js" in ragflow["nats"]["command"]
    lobe = resolved_stack(tmp_path, additions, "lobehub")["services"]
    web = lobe["lobehub"]["environment"]
    assert f":{lobe['db']['environment']['POSTGRES_PASSWORD']}@db:5432/" in web["DATABASE_URL"]
    assert f":{lobe['valkey']['environment']['REDISCLI_AUTH']}@valkey:6379" in web["REDIS_URL"]
    for service in ["storage", "storage-init"]:
        storage = lobe[service]["environment"]
        assert (web["S3_ACCESS_KEY_ID"], web["S3_SECRET_ACCESS_KEY"]) == (storage["RUSTFS_ACCESS_KEY"], storage["RUSTFS_SECRET_KEY"])
    assert web["S3_SECRET_ACCESS_KEY"] not in str(lobe["storage"]["command"]) + lobe["storage-init"]["command"][0]
    assert lobe["lobehub"]["depends_on"]["storage-init"]["condition"] == "service_completed_successfully"
    assert web["AUTH_ALLOWED_EMAILS"] == EXAMPLES["LOBE_ALLOWED_EMAILS"]
    skyvern = resolved_stack(tmp_path, additions, "skyvern")["services"]
    assert f":{skyvern['db']['environment']['POSTGRES_PASSWORD']}@db:5432/" in skyvern["skyvern"]["environment"]["DATABASE_STRING"]
    assert skyvern["skyvern"]["environment"]["LLM_KEY"] == EXAMPLES["SKYVERN_LLM_MODEL"]


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
@pytest.mark.parametrize("slug,service,variable,target", [("subgen", "subgen", "SUBGEN_MEDIA_DIR", "/media"),
                                                          ("lingarr", "lingarr", "LINGARR_MOVIES_DIR", "/movies"),
                                                          ("lingarr", "lingarr", "LINGARR_TV_DIR", "/tv")])
def test_subtitle_tools_write_next_to_existing_media(tmp_path, additions, slug, service, variable, target):
    app = resolved_stack(tmp_path, additions, slug)["services"][service]
    mount = next(volume for volume in app["volumes"] if volume["target"] == target)
    assert mount["type"] == "bind" and not mount.get("read_only")
    assert mount["source"].replace("\\", "/").endswith(EXAMPLES[variable])
    assert_bind_refuses_to_create_host_path(mount, (ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))


LOCAL_LLM_SLUGS = ["lightrag", "gpustack", "sglang", "mistral-rs", "unsloth", "txtai", "surfsense", "speakr",
                   "presenton", "openchamber", "text-generation-webui", "local-deep-research", "sim"]


@pytest.mark.parametrize("slug", ["sglang", "unsloth"])
def test_local_llm_batch_gpu_reservations_require_approval(mcp_results, slug):
    result = mcp_results[slug]
    assert result["plan"]["ready"] is False
    assert result["approved"]["ready"] is True
    assert any("deploy reserves host devices" in item for item in result["plan"]["warnings"])
    assert "MCP approval" in result["app"]["description"]


def test_local_llm_batch_reuses_catalog_services_and_keeps_ports_local(additions):
    def image(path, *keys):
        data = yaml.safe_load((ROOT / path).read_text(encoding="utf-8"))
        for key in keys:
            data = data[key]
        return data
    stacks = {slug: yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))["services"]
              for slug in LOCAL_LLM_SLUGS}
    expected = {("sim", "db"): image("stacks/formbricks/docker-compose.yml", "services", "db", "image"),
                ("sim", "redis"): image("apps/valkey.yaml", "image"),
                ("local-deep-research", "searxng"): image("apps/searxng.yaml", "image")}
    for (slug, service), value in expected.items():
        assert stacks[slug][service]["image"] == value, (slug, service)
    for slug, services in stacks.items():
        for name, service in services.items():
            for key in ["build", "privileged", "cap_add", "devices", "network_mode", "ipc", "pid"]:
                assert key not in service, (slug, name, key)
            assert "docker.sock" not in str(service.get("volumes", [])), (slug, name)
            assert not any(volume.startswith(("/", ".", "~", "$")) for volume in service.get("volumes", [])), (slug, name)
            for port in service.get("ports", []):
                assert port.startswith("127.0.0.1:") or (slug, port) == ("gpustack", "${GPUSTACK_PORT:-8090}:80"), (slug, port)
    for slug, service in [("sim", "db"), ("sim", "redis"), ("sim", "cron"), ("local-deep-research", "searxng")]:
        assert not stacks[slug][service].get("ports"), (slug, service)
    assert {image.split("@")[0].rsplit(":", 1)[1] for name, image in
            ((name, service["image"]) for name, service in stacks["sim"].items()) if "simstudioai" in image} == {"v0.9.79"}
    for slug in ["sglang", "unsloth"]:
        service = stacks[slug][slug]
        assert service["deploy"]["resources"]["reservations"]["devices"][0]["capabilities"] == ["gpu"]
        assert service["shm_size"] == "16gb"
    assert "all host interfaces" in additions["gpustack"]["description"]
    assert "no authentication" in additions["mistral-rs"]["description"]
    for slug in ["surfsense", "text-generation-webui"]:
        assert "AMD64 only" in additions[slug]["description"], slug


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
@pytest.mark.parametrize("slug,service,name,template", [
    ("lightrag", "lightrag", "TOKEN_SECRET", "LIGHTRAG_TOKEN_SECRET"),
    ("lightrag", "lightrag", "LIGHTRAG_API_KEY", "LIGHTRAG_API_KEY"),
    ("unsloth", "unsloth", "UNSLOTH_STUDIO_PASSWORD", "UNSLOTH_STUDIO_PASSWORD"),
    ("unsloth", "unsloth", "JUPYTER_PASSWORD", "UNSLOTH_JUPYTER_PASSWORD"),
    ("txtai", "txtai", "TXTAI_API_TOKEN", "TXTAI_API_TOKEN"),
    ("surfsense", "surfsense", "SURFSENSE_PASSWORD", "SURFSENSE_PASSWORD"),
    ("speakr", "speakr", "ADMIN_PASSWORD", "SPEAKR_ADMIN_PASSWORD"),
    ("presenton", "presenton", "AUTH_PASSWORD", "PRESENTON_ADMIN_PASSWORD"),
    ("openchamber", "openchamber", "OPENCHAMBER_UI_PASSWORD", "OPENCHAMBER_UI_PASSWORD"),
    ("sim", "simstudio", "BETTER_AUTH_SECRET", "SIM_AUTH_SECRET"),
])
def test_local_llm_apps_require_credentials_from_the_template(tmp_path, additions, slug, service, name, template):
    app = resolved_stack(tmp_path, additions, slug)["services"][service]
    assert app["environment"][name] == env_for(additions[slug])[template]
    spec = next(spec for spec in additions[slug]["env"] if spec["name"] == template)
    assert "default" not in spec
    assert all(port["host_ip"] == "127.0.0.1" for port in app["ports"])


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_local_llm_servers_pass_keys_and_logins_on_their_command_lines(tmp_path, additions):
    values = {slug: env_for(additions[slug]) for slug in ["lightrag", "gpustack", "sglang", "text-generation-webui", "txtai"]}
    lightrag = resolved_stack(tmp_path, additions, "lightrag")["services"]["lightrag"]
    assert lightrag["environment"]["AUTH_ACCOUNTS"] == "admin:" + values["lightrag"]["LIGHTRAG_ADMIN_PASSWORD"]
    assert any("host.docker.internal" in host and "host-gateway" in host for host in lightrag["extra_hosts"])
    gpustack = resolved_stack(tmp_path, additions, "gpustack")["services"]["gpustack"]
    assert gpustack["environment"]["GPUSTACK_BOOTSTRAP_PASSWORD"] == values["gpustack"]["GPUSTACK_ADMIN_PASSWORD"]
    assert [(port["host_ip"] if "host_ip" in port else "", port["published"], port["target"]) for port in gpustack["ports"]] == [("", "8090", 80)]
    sglang = resolved_stack(tmp_path, additions, "sglang")["services"]["sglang"]["command"]
    assert sglang[sglang.index("--api-key") + 1] == values["sglang"]["SGLANG_API_KEY"]
    assert sglang[sglang.index("--model-path") + 1] == "Qwen/Qwen3-0.6B"
    textgen = resolved_stack(tmp_path, additions, "text-generation-webui")["services"]["text-generation-webui"]
    arguments = textgen["environment"]["EXTRA_LAUNCH_ARGS"].split()
    assert arguments[arguments.index("--gradio-auth") + 1] == "admin:" + values["text-generation-webui"]["TEXTGEN_PASSWORD"]
    assert arguments[arguments.index("--api-key") + 1] == values["text-generation-webui"]["TEXTGEN_API_KEY"]
    assert "--listen" in arguments and "--api" in arguments
    txtai = resolved_stack(tmp_path, additions, "txtai")
    config = yaml.safe_load(txtai["configs"]["txtai-config"]["content"])
    assert config == {"path": "/data/index", "writable": True,
                      "embeddings": {"path": "sentence-transformers/all-MiniLM-L6-v2", "content": True}}
    service = txtai["services"]["txtai"]
    assert "TOKEN" not in service["environment"]
    assert "sha256sum" in service["command"][0] and service["command"][0].rstrip().endswith("txtai.api:app")
    assert service["environment"]["CONFIG"] == "/config/config.yml"


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_local_llm_stacks_share_credentials_with_their_bundled_services(tmp_path, additions):
    sim = resolved_stack(tmp_path, additions, "sim")["services"]
    password = sim["db"]["environment"]["POSTGRES_PASSWORD"]
    for name in ["simstudio", "realtime", "migrations"]:
        assert sim[name]["environment"]["DATABASE_URL"] == f"postgresql://postgres:{password}@db:5432/simstudio", name
    for name in ["simstudio", "realtime"]:
        assert sim[name]["environment"]["REDIS_URL"] == f"redis://:{sim['redis']['environment']['REDISCLI_AUTH']}@redis:6379"
    app = sim["simstudio"]["environment"]
    for name in ["BETTER_AUTH_SECRET", "INTERNAL_API_SECRET"]:
        assert sim["realtime"]["environment"][name] == app[name]
    assert sim["realtime"]["environment"]["BETTER_AUTH_URL"] == app["NEXT_PUBLIC_APP_URL"] == "http://localhost:3000"
    assert sim["cron"]["environment"]["CRON_SECRET"] == app["CRON_SECRET"]
    assert sim["migrations"]["environment"]["ENCRYPTION_KEY"] == app["ENCRYPTION_KEY"]
    assert app["SOCKET_SERVER_URL"] == "http://realtime:3002"
    assert app["REGISTRATION_MODE"] == env_for(additions["sim"])["SIM_REGISTRATION"]
    for name in ["uploads-init", "migrations"]:
        assert sim[name]["restart"] == "no"
        assert sim["simstudio"]["depends_on"][name]["condition"] == "service_completed_successfully"
    assert sim["uploads-init"]["user"] == "0:0"
    assert {port["published"] for name in ["simstudio", "realtime"] for port in sim[name]["ports"]} == {"3000", "3002"}
    research = resolved_stack(tmp_path, additions, "local-deep-research")["services"]
    ldr = research["local-deep-research"]
    assert ldr["environment"]["LDR_SEARCH_ENGINE_WEB_SEARXNG_DEFAULT_PARAMS_INSTANCE_URL"] == "http://searxng:8080"
    assert ldr["environment"]["LDR_DATA_DIR"] == "/data"
    assert ldr["environment"]["LDR_APP_ALLOW_REGISTRATIONS"] == env_for(additions["local-deep-research"])["LDR_ALLOW_REGISTRATIONS"]
    assert ldr["security_opt"] == ["no-new-privileges:true"] and "cap_drop" not in ldr
    assert not research["searxng"].get("ports")
    surfsense = resolved_stack(tmp_path, additions, "surfsense")["services"]["surfsense"]
    assert surfsense["environment"]["SURFSENSE_LOCAL_PUBLIC_PORT"] == surfsense["ports"][0]["published"] == "4929"
    presenton = resolved_stack(tmp_path, additions, "presenton")["services"]["presenton"]
    assert presenton["environment"]["PRESENTON_HOST_HTTP_PORT"] == presenton["ports"][0]["published"] == "5001"
    assert presenton["environment"]["AUTH_USERNAME"] == "admin"
    speakr = resolved_stack(tmp_path, additions, "speakr")["services"]["speakr"]["environment"]
    assert speakr["ALLOW_REGISTRATION"] == "false" and speakr["ADMIN_EMAIL"] == EXAMPLES["SPEAKR_ADMIN_EMAIL"]


PROXMOX_SLUGS = ["pvepilot", "proxcenter", "pegaprox", "proxmox-datacenter-manager",
                 "proxmox-backup-server", "pbs-client", "pbs-exporter", "proxlb", "pvmss", "pve-panel", "homelable"]


@pytest.mark.parametrize("slug,warning", [("proxmox-datacenter-manager", "privileged"),
                                          ("pbs-client", "PBS_CLIENT_SOURCE_DIR")])
def test_proxmox_batch_host_access_requires_approval(mcp_results, slug, warning):
    result = mcp_results[slug]
    assert result["plan"]["ready"] is False
    assert result["approved"]["ready"] is True
    assert any(warning in item for item in result["plan"]["warnings"])
    assert "MCP" in result["app"]["description"] and "approval" in result["app"]["description"]


def test_proxmox_batch_reuses_catalog_postgres_and_keeps_ports_local(additions):
    postgres = yaml.safe_load((ROOT / "apps/postgresql.yaml").read_text(encoding="utf-8"))["image"]
    stacks = {slug: yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))["services"]
              for slug in PROXMOX_SLUGS}
    for slug in ["proxcenter"]:
        assert stacks[slug]["db"]["image"] == postgres, slug
        assert not stacks[slug]["db"].get("ports"), slug
        assert "pg_isready" in stacks[slug]["db"]["healthcheck"]["test"][1], slug
        assert "AMD64 only" in additions[slug]["description"], slug
    local_exceptions = {("proxmox-backup-server", "${PBS_PORT:-8007}:8007"),
                        ("pbs-exporter", "${PBS_EXPORTER_BIND_IP:-127.0.0.1}:${PBS_EXPORTER_PORT:-10019}:10019")}
    for slug, services in stacks.items():
        for name, service in services.items():
            for key in ["build", "cap_add", "devices", "network_mode", "ipc", "pid"]:
                assert key not in service, (slug, name, key)
            assert service.get("privileged", False) is (slug == "proxmox-datacenter-manager"), (slug, name)
            assert "docker.sock" not in str(service.get("volumes", [])), (slug, name)
            for volume in service.get("volumes", []):
                if isinstance(volume, str):
                    assert not volume.startswith(("/", ".", "~", "$")), (slug, name, volume)
                else:
                    assert (slug, volume["source"]) == ("pbs-client", "${PBS_CLIENT_SOURCE_DIR:?Set PBS_CLIENT_SOURCE_DIR}")
            for port in service.get("ports", []):
                assert port.startswith("127.0.0.1:") or (slug, port) in local_exceptions, (slug, port)
            assert not service["image"].endswith(":latest") or slug == "pbs-client", (slug, name)
    assert "all host interfaces" in additions["proxmox-backup-server"]["description"]


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_proxmox_batch_passes_credentials_and_hardening_to_the_apps(tmp_path, additions):
    values = {slug: env_for(additions[slug]) for slug in PROXMOX_SLUGS}
    pvepilot = resolved_stack(tmp_path, additions, "pvepilot")["services"]["pvepilot"]
    assert pvepilot["environment"]["MCP_AUTH_TOKEN"] == values["pvepilot"]["PVEPILOT_AUTH_TOKEN"]
    assert pvepilot["environment"]["PROXMOX_TOKEN_SECRET"] == values["pvepilot"]["PVEPILOT_TOKEN_SECRET"]
    assert pvepilot["environment"]["PROXMOX_ENABLE_WRITE"] == "false"
    assert pvepilot["read_only"] is True and pvepilot["cap_drop"] == ["ALL"]
    assert pvepilot["security_opt"] == ["no-new-privileges:true"]
    assert [volume["read_only"] for volume in pvepilot["volumes"]] == [True]
    proxcenter = resolved_stack(tmp_path, additions, "proxcenter")["services"]
    password = proxcenter["db"]["environment"]["POSTGRES_PASSWORD"]
    app = proxcenter["proxcenter"]["environment"]
    assert app["DATABASE_URL"] == f"postgresql://proxcenter:{password}@db:5432/proxcenter?schema=public"
    assert app["APP_SECRET"] == values["proxcenter"]["PROXCENTER_APP_SECRET"]
    assert app["NEXTAUTH_SECRET"] == values["proxcenter"]["PROXCENTER_AUTH_SECRET"]
    assert app["NEXTAUTH_URL"] == app["APP_URL"] == "http://localhost:3000"
    pdm = resolved_stack(tmp_path, additions, "proxmox-datacenter-manager")["services"]["pdm"]
    assert pdm["environment"]["PASSWORD"] == values["proxmox-datacenter-manager"]["PDM_ROOT_PASSWORD"]
    pbs = resolved_stack(tmp_path, additions, "proxmox-backup-server")["services"]["pbs"]
    assert pbs["environment"]["PASSWORD"] == values["proxmox-backup-server"]["PBS_ROOT_PASSWORD"]
    assert [(port.get("host_ip", ""), port["published"]) for port in pbs["ports"]] == [("", "8007")]
    assert "/run" in pbs["tmpfs"]
    client = resolved_stack(tmp_path, additions, "pbs-client")["services"]["pbs-client"]
    assert client["environment"]["PBS_API_KEY_NAME"] == "backup@pbs!docker"
    assert client["environment"]["PBS_MASTER_KEY"] == "off" and client["environment"]["UNENCRYPTED"] == "0"
    source = next(volume for volume in client["volumes"] if volume["type"] == "bind")
    assert source["source"] == "/srv/backup-source" and source["target"] == "/backups/data" and source["read_only"] is True
    assert_bind_refuses_to_create_host_path(source, (ROOT / additions["pbs-client"]["compose"]).read_text(encoding="utf-8"))
    exporter = resolved_stack(tmp_path, additions, "pbs-exporter")["services"]["pbs-exporter"]
    assert exporter["environment"]["PBS_API_TOKEN"] == values["pbs-exporter"]["PBS_EXPORTER_TOKEN_SECRET"]
    assert [(port["host_ip"], port["published"]) for port in exporter["ports"]] == [("127.0.0.1", "10019")]
    pvmss = resolved_stack(tmp_path, additions, "pvmss")["services"]["pvmss"]["environment"]
    assert pvmss["ADMIN_PASSWORD_HASH"].replace("$$", "$") == EXAMPLES["PVMSS_ADMIN_PASSWORD_HASH"]
    assert pvmss["PVMSS_CLUSTER_SOURCE"] == "proxmox" and pvmss["PVMSS_DB_PATH"] == "/data/pvmss.db"
    panel = resolved_stack(tmp_path, additions, "pve-panel")["services"]["pve-panel"]
    assert panel["environment"]["INITIAL_ADMIN_PASSWORD"] == values["pve-panel"]["PVE_PANEL_ADMIN_PASSWORD"]
    assert panel["environment"]["COOKIE_SECURE"] == "true" and panel["init"] is True
    assert {(port["host_ip"], port["target"]) for port in panel["ports"]} == {("127.0.0.1", 3000), ("127.0.0.1", 3001)}
    homelable = resolved_stack(tmp_path, additions, "homelable")["services"]
    backend = homelable["backend"]["environment"]
    assert backend["AUTH_PASSWORD_HASH"].replace("$$", "$") == EXAMPLES["HOMELABLE_PASSWORD_HASH"]
    assert backend["SECRET_KEY"] == values["homelable"]["HOMELABLE_SECRET_KEY"] and backend["AUTH_MODE"] == "local"
    assert json.loads(backend["CORS_ORIGINS"]) == ["http://localhost:3000"]
    assert json.loads(backend["SCANNER_RANGES"]) == ["192.168.1.0/24"]
    assert backend["PROXMOX_PORT"] == "8006" and backend["PROXMOX_VERIFY_TLS"] == "true"
    assert "mcp" not in homelable and "cap_add" not in homelable["backend"] and not homelable["backend"].get("ports")
    assert [(port["host_ip"], port["published"], port["target"]) for port in homelable["frontend"]["ports"]] == [("127.0.0.1", "3000", 80)]


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_proxlb_inline_configuration_starts_without_migrations(tmp_path, additions):
    values = env_for(additions["proxlb"])
    stack = resolved_stack(tmp_path, additions, "proxlb")
    assert stack["services"]["proxlb"]["configs"][0]["target"] == "/etc/proxlb/proxlb.yaml"
    config = yaml.safe_load(stack["configs"]["proxlb-config"]["content"])
    assert config["proxmox_api"] == {"hosts": ["pve1.example.com", "192.0.2.21"], "user": "proxlb@pve",
                                     "token_id": values["PROXLB_TOKEN_ID"], "token_secret": values["PROXLB_TOKEN_SECRET"],
                                     "ssl_verification": True, "timeout": 10, "retries": 3, "wait_time": 10}
    assert config["balancing"]["enable"] is False
    assert config["balancing"]["method"] == "memory" and config["balancing"]["mode"] == "used"
    assert config["balancing"]["balanciness"] == 5
    assert config["service"]["daemon"] is True and config["service"]["enable_ha"] is False
    assert config["service"]["schedule"] == {"interval": 12, "format": "hours"}


COMMERCE_SLUGS = ["prestashop", "evershop"]


def test_commerce_batch_pins_images_reuses_catalog_services_and_keeps_ports_local(additions):
    postgres = yaml.safe_load((ROOT / "apps/postgresql.yaml").read_text(encoding="utf-8"))["image"]
    stacks = {slug: yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))["services"]
              for slug in COMMERCE_SLUGS}
    assert stacks["evershop"]["db"]["image"] == postgres
    assert stacks["prestashop"]["db"]["image"] == "mysql:8.4"
    for slug, services in stacks.items():
        for name, service in services.items():
            assert ":" in service["image"] and not service["image"].endswith(":latest"), (slug, name)
            for key in ["build", "privileged", "cap_add", "devices", "network_mode", "ipc", "pid"]:
                assert key not in service, (slug, name, key)
            assert all(isinstance(volume, str) and not volume.startswith(("/", ".", "~", "$"))
                       for volume in service.get("volumes", [])), (slug, name)
            assert all(port.startswith("127.0.0.1:") for port in service.get("ports", [])), (slug, name)
    for slug, name in [("prestashop", "db"), ("evershop", "db")]:
        assert not stacks[slug][name].get("ports"), (slug, name)


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_commerce_batch_shares_credentials_with_bundled_databases(tmp_path, additions):
    values = {slug: env_for(additions[slug]) for slug in COMMERCE_SLUGS}
    presta = resolved_stack(tmp_path, additions, "prestashop")["services"]
    shop = presta["prestashop"]["environment"]
    assert shop["DB_PASSWD"] == presta["db"]["environment"]["MYSQL_PASSWORD"] == values["prestashop"]["PRESTASHOP_DB_PASSWORD"]
    assert shop["DB_USER"] == presta["db"]["environment"]["MYSQL_USER"] and shop["DB_NAME"] == presta["db"]["environment"]["MYSQL_DATABASE"]
    assert shop["PS_INSTALL_AUTO"] == "1" and shop["PS_FOLDER_ADMIN"] == "admin-7f3k9"
    assert shop["ADMIN_PASSWD"] == values["prestashop"]["PRESTASHOP_ADMIN_PASSWORD"] and shop["ADMIN_MAIL"] == "admin@example.com"
    assert "MYSQL_ROOT_PASSWORD" not in presta["db"]["environment"]
    assert presta["prestashop"]["depends_on"]["db"]["condition"] == "service_healthy"
    evershop = resolved_stack(tmp_path, additions, "evershop")["services"]
    assert evershop["evershop"]["environment"]["DB_PASSWORD"] == evershop["db"]["environment"]["POSTGRES_PASSWORD"]
    assert evershop["evershop"]["environment"]["DB_SSLMODE"] == "disable"


FORUM_SLUGS = ["humhub", "remark42", "isso"]


def test_forum_batch_pins_images_keeps_ports_local_and_database_private(additions):
    stacks = {slug: yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))["services"]
              for slug in FORUM_SLUGS}
    for slug, services in stacks.items():
        for name, service in services.items():
            assert ":" in service["image"] and not service["image"].endswith(":latest"), (slug, name)
            for key in ["build", "privileged", "cap_add", "devices", "network_mode", "ipc", "pid"]:
                assert key not in service, (slug, name, key)
            assert all(isinstance(volume, str) and not volume.startswith(("/", ".", "~", "$"))
                       for volume in service.get("volumes", [])), (slug, name)
            assert all(port.startswith("127.0.0.1:") for port in service.get("ports", [])), (slug, name)
    humhub = stacks["humhub"]
    assert humhub["db"]["image"] == "mariadb:11.8" and not humhub["db"].get("ports")
    assert humhub["db"]["environment"]["MARIADB_RANDOM_ROOT_PASSWORD"] == "1"
    assert humhub["humhub"]["depends_on"]["db"]["condition"] == "service_healthy"
    assert "AMD64 only" in additions["humhub"]["description"]


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_forum_batch_shares_credentials_and_generates_comment_server_configuration(tmp_path, additions):
    values = {slug: env_for(additions[slug]) for slug in FORUM_SLUGS}
    humhub = resolved_stack(tmp_path, additions, "humhub")["services"]
    environment = humhub["humhub"]["environment"]
    assert environment["HUMHUB_CONFIG__COMPONENTS__DB__PASSWORD"] == humhub["db"]["environment"]["MARIADB_PASSWORD"]
    assert environment["HUMHUB_CONFIG__COMPONENTS__DB__DSN"] == "mysql:host=db;dbname=humhub"
    assert environment["SERVER_NAME"] == ":80"
    assert json.loads(environment["HUMHUB_WEB_CONFIG__COMPONENTS__REQUEST__TRUSTED_HOSTS"]) == ["172.16.0.0/12", "192.168.0.0/16"]
    remark = resolved_stack(tmp_path, additions, "remark42")["services"]["remark42"]["environment"]
    assert remark["SECRET"] == values["remark42"]["REMARK42_SECRET"]
    assert (remark["AUTH_EMAIL_ENABLE"], remark["AUTH_ANON"]) == ("true", "false")
    isso = resolved_stack(tmp_path, additions, "isso")
    config = configparser.ConfigParser(interpolation=None)
    config.read_string(isso["configs"]["isso"]["content"].replace("$$", "$"))
    assert config["general"]["host"] == "https://blog.example.com"
    assert config["general"]["dbpath"] == "/db/comments.db"
    assert config["admin"]["enabled"] == "true" and config["admin"]["password"] == values["isso"]["ISSO_ADMIN_PASSWORD"]
    assert config["hash"]["salt"] == values["isso"]["ISSO_HASH_SALT"] and config["moderation"]["enabled"] == "true"
    assert isso["services"]["isso"]["environment"]["ISSO_SETTINGS"] == "/etc/isso/isso.cfg"
    assert isso["services"]["isso"]["configs"][0]["target"] == "/etc/isso/isso.cfg"


WAF_SLUGS = ["bunkerweb", "anubis"]


def test_waf_batch_pins_images_and_publishes_only_the_proxy_publicly(additions):
    stacks = {slug: yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))["services"]
              for slug in WAF_SLUGS}
    for slug, services in stacks.items():
        for name, service in services.items():
            assert ":" in service["image"] and not service["image"].endswith(":latest"), (slug, name)
            for key in ["build", "privileged", "cap_add", "devices", "network_mode", "ipc", "pid"]:
                assert key not in service, (slug, name, key)
            assert all(isinstance(volume, str) and not volume.startswith(("/", ".", "~", "$"))
                       for volume in service.get("volumes", [])), (slug, name)
            if (slug, name) != ("bunkerweb", "bunkerweb"):
                assert all(port.startswith("127.0.0.1:") for port in service.get("ports", [])), (slug, name)
    bunkerweb = stacks["bunkerweb"]
    assert bunkerweb["bunkerweb"]["ports"] == ["${BUNKERWEB_HTTP_PORT:-80}:8080/tcp", "${BUNKERWEB_HTTPS_PORT:-443}:8443/tcp",
                                               "${BUNKERWEB_HTTPS_PORT:-443}:8443/udp"]
    assert "all host interfaces" in additions["bunkerweb"]["description"]
    for name in ["bw-db", "redis", "bw-scheduler"]:
        assert not bunkerweb[name].get("ports"), name
    assert bunkerweb["bw-db"]["networks"] == ["bw-db"] and "bw-db" not in bunkerweb["bunkerweb"]["networks"]
    assert bunkerweb["bw-db"]["image"] == yaml.safe_load((ROOT / "apps/postgresql.yaml").read_text(encoding="utf-8"))["image"]
    assert bunkerweb["redis"]["image"] == yaml.safe_load((ROOT / "apps/valkey.yaml").read_text(encoding="utf-8"))["image"]
    for slug, name in [("bunkerweb", "bunkerweb"), ("anubis", "anubis")]:
        assert stacks[slug][name]["extra_hosts"] == ["host.docker.internal:host-gateway"], slug


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_waf_batch_shares_internal_credentials_and_configures_the_upstream(tmp_path, additions):
    values = {slug: env_for(additions[slug]) for slug in WAF_SLUGS}
    bunkerweb = resolved_stack(tmp_path, additions, "bunkerweb")
    services = bunkerweb["services"]
    token = values["bunkerweb"]["BUNKERWEB_API_TOKEN"]
    database = f"postgresql://bunkerweb:{values['bunkerweb']['BUNKERWEB_DB_PASSWORD']}@bw-db:5432/db"
    for name in ["bunkerweb", "bw-scheduler", "bw-ui"]:
        assert services[name]["environment"]["API_TOKEN"] == token, name
        assert services[name]["environment"]["API_WHITELIST_IP"] == "127.0.0.0/8 10.20.30.0/24", name
    for name in ["bw-scheduler", "bw-ui"]:
        assert services[name]["environment"]["DATABASE_URI"] == database, name
    assert services["bw-db"]["environment"]["POSTGRES_PASSWORD"] == values["bunkerweb"]["BUNKERWEB_DB_PASSWORD"]
    assert bunkerweb["networks"]["bw-universe"]["ipam"]["config"] == [{"subnet": "10.20.30.0/24"}]
    scheduler = services["bw-scheduler"]["environment"]
    assert scheduler["BUNKERWEB_INSTANCES"] in services and scheduler["REDIS_HOST"] in services
    assert scheduler["MULTISITE"] == "yes" and scheduler["SERVER_NAME"] == ""
    ui = services["bw-ui"]["environment"]
    assert (ui["ADMIN_USERNAME"], ui["PROXY_NUMBERS"]) == ("admin", "0")
    assert ui["ADMIN_PASSWORD"] == values["bunkerweb"]["BUNKERWEB_ADMIN_PASSWORD"]
    assert "UI_HOST" not in scheduler
    anubis = resolved_stack(tmp_path, additions, "anubis")["services"]["anubis"]
    assert anubis["environment"]["TARGET"] == "http://host.docker.internal:8080"
    assert anubis["environment"]["ED25519_PRIVATE_KEY_HEX"] == values["anubis"]["ANUBIS_PRIVATE_KEY"]
    assert anubis["environment"]["BIND"] == ":8923"
    assert [(port["host_ip"], port["published"], port["target"]) for port in anubis["ports"]] == [("127.0.0.1", "8923", 8923)]
    assert anubis["healthcheck"]["test"] == ["CMD", "anubis", "--healthcheck"]


GATEWAY_SLUGS = ["kong", "hasura", "tyk", "novu"]


def test_gateway_batch_pins_images_keeps_ports_local_and_backends_private(additions):
    postgres = yaml.safe_load((ROOT / "apps/postgresql.yaml").read_text(encoding="utf-8"))["image"]
    valkey = yaml.safe_load((ROOT / "apps/valkey.yaml").read_text(encoding="utf-8"))["image"]
    stacks = {slug: yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))["services"]
              for slug in GATEWAY_SLUGS}
    for slug, services in stacks.items():
        for name, service in services.items():
            assert ":" in service["image"] and not service["image"].endswith(":latest"), (slug, name)
            for key in ["build", "privileged", "cap_add", "devices", "network_mode", "ipc", "pid", "user"]:
                assert key not in service, (slug, name, key)
            assert all(isinstance(volume, str) and not volume.startswith(("/", ".", "~", "$"))
                       for volume in service.get("volumes", [])), (slug, name)
            assert all(port.startswith("127.0.0.1:") for port in service.get("ports", [])), (slug, name)
    for slug, name in [("kong", "db"), ("hasura", "db"), ("tyk", "redis"), ("novu", "mongodb"), ("novu", "redis"),
                       ("novu", "worker")]:
        assert not stacks[slug][name].get("ports"), (slug, name)
    # Kong 3.9 is not listed as tested with PostgreSQL 18, whose image also moved the data directory.
    assert stacks["kong"]["db"]["image"].startswith("postgres:16.") and stacks["kong"]["db"]["volumes"] == ["database:/var/lib/postgresql/data"]
    assert stacks["hasura"]["db"]["image"] == postgres
    assert stacks["tyk"]["redis"]["image"] == stacks["novu"]["redis"]["image"] == valkey
    for slug, name in [("kong", "migrations"), ("tyk", "permissions")]:
        assert stacks[slug][name]["restart"] == "no", slug
    assert stacks["kong"]["kong"]["depends_on"]["migrations"]["condition"] == "service_completed_successfully"
    assert stacks["tyk"]["tyk"]["depends_on"]["permissions"]["condition"] == "service_completed_successfully"
    assert stacks["tyk"]["permissions"]["command"] == ["chown", "-R", "65532:65532", "/apps", "/policies"]
    assert "no authentication" in additions["kong"]["description"]


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_gateway_batch_shares_credentials_and_wires_browser_addresses(tmp_path, additions):
    values = {slug: env_for(additions[slug]) for slug in GATEWAY_SLUGS}
    kong = resolved_stack(tmp_path, additions, "kong")["services"]
    password = values["kong"]["KONG_DB_PASSWORD"]
    assert kong["db"]["environment"]["POSTGRES_PASSWORD"] == password
    for name in ["kong", "migrations"]:
        assert kong[name]["environment"]["KONG_PG_PASSWORD"] == password, name
        assert kong[name]["environment"]["KONG_PG_HOST"] == "db" and kong[name]["environment"]["KONG_DATABASE"] == "postgres"
    assert kong["migrations"]["command"] == ["sh", "-c", "kong migrations bootstrap && kong migrations up && kong migrations finish"]
    assert kong["kong"]["environment"]["KONG_ADMIN_GUI_API_URL"] == "http://localhost:8001"
    assert kong["kong"]["environment"]["KONG_ANONYMOUS_REPORTS"] == "off"
    hasura = resolved_stack(tmp_path, additions, "hasura")["services"]
    environment = hasura["hasura"]["environment"]
    database = f"postgres://hasura:{values['hasura']['HASURA_DB_PASSWORD']}@db:5432/hasura"
    assert environment["HASURA_GRAPHQL_METADATA_DATABASE_URL"] == environment["PG_DATABASE_URL"] == database
    assert environment["HASURA_GRAPHQL_ADMIN_SECRET"] == values["hasura"]["HASURA_ADMIN_SECRET"]
    assert (environment["HASURA_GRAPHQL_DEV_MODE"], environment["HASURA_GRAPHQL_ENABLE_TELEMETRY"]) == ("false", "false")
    tyk = resolved_stack(tmp_path, additions, "tyk")["services"]
    environment = tyk["tyk"]["environment"]
    assert environment["TYK_GW_SECRET"] == values["tyk"]["TYK_SECRET"] and environment["TYK_GW_STORAGE_HOST"] in tyk
    targets = {volume["source"]: volume["target"] for volume in tyk["tyk"]["volumes"]}
    assert (targets["apps"], targets["policies"]) == (environment["TYK_GW_APPPATH"], environment["TYK_GW_POLICIES_POLICYPATH"])
    assert not any(target.startswith("/opt/tyk-gateway") for target in targets.values())
    novu = resolved_stack(tmp_path, additions, "novu")["services"]
    mongo = f"mongodb://novu:{values['novu']['NOVU_MONGO_PASSWORD']}@mongodb:27017/novu-db?authSource=admin"
    assert novu["mongodb"]["environment"]["MONGO_INITDB_ROOT_PASSWORD"] == values["novu"]["NOVU_MONGO_PASSWORD"]
    for name in ["api", "worker", "ws"]:
        assert novu[name]["environment"]["MONGO_URL"] == mongo, name
        assert novu[name]["environment"]["REDIS_HOST"] in novu, name
    for name in ["api", "ws"]:
        assert novu[name]["environment"]["JWT_SECRET"] == values["novu"]["NOVU_JWT_SECRET"], name
    for name in ["api", "worker"]:
        assert novu[name]["environment"]["STORE_ENCRYPTION_KEY"] == "c" * 32, name
    api = novu["api"]["environment"]
    assert (api["FRONT_BASE_URL"], api["DISABLE_USER_REGISTRATION"], api["IS_SELF_HOSTED"]) == ("http://localhost:4000", "false", "true")
    assert novu["dashboard"]["environment"] == {"VITE_API_HOSTNAME": "http://localhost:3000",
                                                "VITE_WEBSOCKET_HOSTNAME": "http://localhost:3002"}


BI_SLUGS = ["redash", "mathesar", "datasette", "airflow"]


def test_bi_batch_pins_images_keeps_ports_local_and_backends_private(additions):
    postgres = yaml.safe_load((ROOT / "apps/postgresql.yaml").read_text(encoding="utf-8"))["image"]
    valkey = yaml.safe_load((ROOT / "apps/valkey.yaml").read_text(encoding="utf-8"))["image"]
    stacks = {slug: yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))["services"]
              for slug in BI_SLUGS}
    for slug, services in stacks.items():
        for name, service in services.items():
            assert ":" in service["image"] and not service["image"].endswith(":latest"), (slug, name)
            for key in ["build", "privileged", "cap_add", "devices", "network_mode", "ipc", "pid"]:
                assert key not in service, (slug, name, key)
            assert all(isinstance(volume, str) and not volume.startswith(("/", ".", "~", "$"))
                       for volume in service.get("volumes", [])), (slug, name)
            assert all(port.startswith("127.0.0.1:") for port in service.get("ports", [])), (slug, name)
            if name == "db":
                assert service["image"] == postgres and service["volumes"] == ["database:/var/lib/postgresql"], slug
            if name == "redis":
                assert service["image"] == valkey, slug
    published = {slug: [name for name, service in services.items() if service.get("ports")]
                 for slug, services in stacks.items()}
    assert published == {"redash": ["server"], "mathesar": ["mathesar"], "datasette": ["datasette"],
                         "airflow": ["apiserver"]}
    # Only the Airflow one-shot runs as root, to hand the shared volumes to the image's airflow user.
    assert [(slug, name) for slug, services in stacks.items() for name, service in services.items()
            if "user" in service] == [("airflow", "init")]
    assert stacks["airflow"]["init"]["user"] == "0:0"
    for slug, name in [("redash", "migrations"), ("airflow", "init")]:
        assert stacks[slug][name]["restart"] == "no", slug
        for other, service in stacks[slug].items():
            if other not in {name, "db", "redis"}:
                assert service["depends_on"][name]["condition"] == "service_completed_successfully", (slug, other)
    airflow_images = {service["image"] for name, service in stacks["airflow"].items() if name != "db"}
    assert airflow_images == {additions["airflow"]["image"]}
    assert {service["image"] for name, service in stacks["redash"].items() if name not in {"db", "redis"}} == {
        additions["redash"]["image"]}
    assert "no login" in additions["datasette"]["description"]


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_bi_batch_shares_credentials_between_services(tmp_path, additions):
    values = {slug: env_for(additions[slug]) for slug in BI_SLUGS}
    redash = resolved_stack(tmp_path, additions, "redash")["services"]
    database = f"postgresql://redash:{values['redash']['REDASH_DB_PASSWORD']}@db/redash"
    assert redash["db"]["environment"]["POSTGRES_PASSWORD"] == values["redash"]["REDASH_DB_PASSWORD"]
    for name in ["server", "scheduler", "worker", "migrations"]:
        environment = redash[name]["environment"]
        assert environment["REDASH_DATABASE_URL"] == database, name
        assert environment["REDASH_COOKIE_SECRET"] == values["redash"]["REDASH_COOKIE_SECRET"], name
        assert environment["REDASH_SECRET_KEY"] == values["redash"]["REDASH_SECRET_KEY"], name
        assert environment["REDASH_REDIS_URL"] == "redis://redis:6379/0", name
    assert redash["migrations"]["entrypoint"] == ["/bin/sh", "-c"]
    assert redash["migrations"]["command"] == ["/app/manage.py database create_tables && /app/manage.py db upgrade"]
    assert redash["server"]["environment"]["REDASH_GUNICORN_BIND"] == "0.0.0.0:5000"
    assert set(redash["worker"]["environment"]["QUEUES"].split(",")) == {
        "queries", "scheduled_queries", "schemas", "periodic", "emails", "default"}
    mathesar = resolved_stack(tmp_path, additions, "mathesar")["services"]
    environment = mathesar["mathesar"]["environment"]
    assert environment["POSTGRES_PASSWORD"] == mathesar["db"]["environment"]["POSTGRES_PASSWORD"] == values[
        "mathesar"]["MATHESAR_DB_PASSWORD"]
    assert (environment["POSTGRES_HOST"], environment["POSTGRES_DB"], environment["POSTGRES_USER"]) == (
        "db", mathesar["db"]["environment"]["POSTGRES_DB"], mathesar["db"]["environment"]["POSTGRES_USER"])
    assert environment["ALLOWED_HOSTS"] == ".localhost, 127.0.0.1, [::1]"
    assert environment["SECRET_KEY"] == values["mathesar"]["MATHESAR_SECRET_KEY"]
    datasette = resolved_stack(tmp_path, additions, "datasette")["services"]["datasette"]
    assert datasette["command"] == ["datasette", "serve", "/data", "--host", "0.0.0.0", "--port", "8001"]
    airflow = resolved_stack(tmp_path, additions, "airflow")["services"]
    shared = {key: value for key, value in airflow["init"]["environment"].items() if not key.startswith("_AIRFLOW")}
    for name in ["apiserver", "scheduler", "dag-processor", "triggerer"]:
        assert airflow[name]["environment"] == shared, name
        assert {volume["source"] for volume in airflow[name]["volumes"]} == {"dags", "logs", "plugins"}, name
    assert shared["AIRFLOW__DATABASE__SQL_ALCHEMY_CONN"] == (
        f"postgresql+psycopg://airflow:{values['airflow']['AIRFLOW_DB_PASSWORD']}@db/airflow")
    assert shared["AIRFLOW__CORE__EXECUTION_API_SERVER_URL"] == "http://apiserver:8080/execution/"
    assert (shared["AIRFLOW__CORE__EXECUTOR"], shared["AIRFLOW__CORE__LOAD_EXAMPLES"]) == ("LocalExecutor", "false")
    assert shared["AIRFLOW__CORE__AUTH_MANAGER"].endswith(".FabAuthManager")
    for key, name in [("AIRFLOW__CORE__FERNET_KEY", "AIRFLOW_FERNET_KEY"), ("AIRFLOW__API__SECRET_KEY", "AIRFLOW_SECRET_KEY"),
                      ("AIRFLOW__API_AUTH__JWT_SECRET", "AIRFLOW_JWT_SECRET")]:
        assert shared[key] == values["airflow"][name], key
    init = airflow["init"]["environment"]
    assert (init["_AIRFLOW_DB_MIGRATE"], init["_AIRFLOW_WWW_USER_CREATE"], init["_AIRFLOW_WWW_USER_USERNAME"]) == (
        "true", "true", "admin")
    assert init["_AIRFLOW_WWW_USER_PASSWORD"] == values["airflow"]["AIRFLOW_ADMIN_PASSWORD"]
    assert "/entrypoint airflow version" in airflow["init"]["command"][0]
    assert "chown -R 50000:0" in airflow["init"]["command"][0]
    check = airflow["scheduler"]["healthcheck"]["test"][1].replace("$$", "$")
    assert check == 'airflow jobs check --job-type SchedulerJob --hostname "${HOSTNAME}"'


MAIL_SLUGS = ["mailu", "addy"]


def test_mail_batch_pins_images_and_publishes_only_mail_ports(additions):
    valkey = yaml.safe_load((ROOT / "apps/valkey.yaml").read_text(encoding="utf-8"))["image"]
    mariadb = yaml.safe_load((ROOT / "stacks/humhub/docker-compose.yml").read_text(encoding="utf-8"))["services"]["db"]["image"]
    stacks = {slug: yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))
              for slug in MAIL_SLUGS}
    for slug, stack in stacks.items():
        for name, service in stack["services"].items():
            assert ":" in service["image"] and not service["image"].endswith(":latest"), (slug, name)
            for key in ["build", "privileged", "cap_add", "devices", "network_mode", "ipc", "pid", "user"]:
                assert key not in service, (slug, name, key)
            assert all(isinstance(volume, str) and not volume.startswith(("/", ".", "~", "$"))
                       for volume in service.get("volumes", [])), (slug, name)
        assert stack["services"]["redis"]["image"] == valkey, slug
    mailu = stacks["mailu"]["services"]
    assert {service["image"].rsplit(":", 1)[1] for name, service in mailu.items() if name != "redis"} == {
        additions["mailu"]["image"].rsplit(":", 1)[1]}
    assert [name for name, service in mailu.items() if service.get("ports")] == ["front"]
    assert mailu["front"]["ports"][:2] == ["${MAILU_HTTP_PORT:-80}:80", "${MAILU_HTTPS_PORT:-443}:443"]
    assert {port.split(":")[0] for port in mailu["front"]["ports"][2:]} == {
        "25", "465", "587", "110", "995", "143", "993", "4190"}
    # The resolver's fixed address must sit in the subnet that Mailu trusts and that every service uses for DNS.
    subnet = stacks["mailu"]["networks"]["default"]["ipam"]["config"][0]["subnet"]
    resolver = mailu["resolver"]["networks"]["default"]["ipv4_address"]
    assert ipaddress.ip_address(resolver) in ipaddress.ip_network(subnet)
    shared = stacks["mailu"]["x-mailu-environment"]
    assert shared["SUBNET"] == subnet and shared["DISABLE_STATISTICS"] == "True"
    for name, service in mailu.items():
        if name in {"front", "admin", "imap", "smtp", "antispam", "redis"}:
            assert service.get("dns") == [resolver], name
        if name != "redis":
            assert {key: service["environment"][key] for key in shared} == shared, name
    assert mailu["webmail"]["networks"] == ["webmail"] and "webmail" in mailu["front"]["networks"]
    assert set(mailu["admin"]["environment"]) - set(shared) == {
        "INITIAL_ADMIN_ACCOUNT", "INITIAL_ADMIN_DOMAIN", "INITIAL_ADMIN_PW", "INITIAL_ADMIN_MODE"}
    assert all("INITIAL_ADMIN_PW" not in service["environment"] for name, service in mailu.items()
               if name not in {"admin", "redis"})
    addy = stacks["addy"]["services"]
    assert addy["db"]["image"] == mariadb
    assert addy["addy"]["ports"] == ["127.0.0.1:${ADDY_PORT:-8000}:8000", "25:25"]
    assert not addy["db"].get("ports") and not addy["redis"].get("ports")


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_mail_batch_wires_domains_credentials_and_resolvers(tmp_path, additions):
    values = {slug: env_for(additions[slug]) for slug in MAIL_SLUGS}
    mailu = resolved_stack(tmp_path, additions, "mailu")["services"]
    for name in ["front", "resolver", "admin", "imap", "smtp", "antispam", "webmail"]:
        environment = mailu[name]["environment"]
        assert (environment["DOMAIN"], environment["HOSTNAMES"]) == ("example.com", "mail.example.com"), name
        assert environment["SECRET_KEY"] == values["mailu"]["MAILU_SECRET_KEY"], name
        assert (environment["TLS_FLAVOR"], environment["WEBMAIL"]) == ("letsencrypt", "roundcube"), name
    admin = mailu["admin"]["environment"]
    assert (admin["INITIAL_ADMIN_ACCOUNT"], admin["INITIAL_ADMIN_DOMAIN"], admin["INITIAL_ADMIN_MODE"]) == (
        "admin", "example.com", "ifmissing")
    assert admin["INITIAL_ADMIN_PW"] == values["mailu"]["MAILU_ADMIN_PASSWORD"]
    assert mailu["antispam"]["hostname"] == "antispam"
    addy = resolved_stack(tmp_path, additions, "addy")["services"]
    environment = addy["addy"]["environment"]
    assert environment["DB_PASSWORD"] == addy["db"]["environment"]["MARIADB_PASSWORD"] == values["addy"]["ADDY_DB_PASSWORD"]
    assert (environment["DB_HOST"], environment["DB_DATABASE"], environment["DB_USERNAME"]) == (
        "db", addy["db"]["environment"]["MARIADB_DATABASE"], addy["db"]["environment"]["MARIADB_USER"])
    assert (environment["ANONADDY_DOMAIN"], environment["ANONADDY_HOSTNAME"], environment["ANONADDY_ADMIN_USERNAME"]) == (
        "example.org", "mail.example.org", "owner")
    # Docker's embedded DNS server; the image default 127.0.0.1 has no resolver inside the container.
    assert environment["ANONADDY_DNS_RESOLVER"] == "127.0.0.11"
    assert (environment["ANONADDY_ENABLE_REGISTRATION"], environment["RSPAMD_ENABLE"], environment["APP_DEBUG"]) == (
        "true", "true", "false")
    assert environment["REDIS_HOST"] in addy


MAP_SLUGS = ["osrm", "valhalla", "open-meteo", "tileserver-gl", "martin"]


def test_map_batch_pins_images_and_keeps_ports_local(additions):
    stacks = {slug: yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))["services"]
              for slug in MAP_SLUGS}
    for slug, services in stacks.items():
        for name, service in services.items():
            assert ":" in service["image"] and not service["image"].endswith(":latest"), (slug, name)
            for key in ["build", "privileged", "cap_add", "devices", "network_mode", "ipc", "pid", "user"]:
                assert key not in service, (slug, name, key)
            assert all(isinstance(volume, str) and not volume.startswith(("/", ".", "~", "$"))
                       for volume in service.get("volumes", [])), (slug, name)
            assert all(port.startswith("127.0.0.1:") for port in service.get("ports", [])), (slug, name)
    published = {slug: [name for name, service in services.items() if service.get("ports")]
                 for slug, services in stacks.items()}
    assert published == {"osrm": ["osrm"], "valhalla": ["valhalla"], "open-meteo": ["open-meteo"],
                         "tileserver-gl": ["tileserver"], "martin": ["martin", "db"]}
    # The web or API port comes first, so the deploy plan suggests it.
    assert stacks["martin"]["martin"]["ports"] == ["127.0.0.1:${MARTIN_PORT:-3000}:3000"]
    osrm = stacks["osrm"]
    assert osrm["osrm"]["image"] == osrm["prepare"]["image"] == additions["osrm"]["image"]
    for name in ["download", "prepare"]:
        assert osrm[name]["restart"] == "no", name
    assert osrm["prepare"]["depends_on"]["download"]["condition"] == "service_completed_successfully"
    assert osrm["osrm"]["depends_on"]["prepare"]["condition"] == "service_completed_successfully"
    assert {tuple(service["volumes"]) for service in osrm.values()} == {("data:/data",)}
    profiles = next(spec for spec in additions["osrm"]["env"] if spec["name"] == "OSRM_PROFILE")
    assert [option["value"] for option in profiles["select"]] == ["car", "bicycle", "foot"]
    for slug in ["valhalla", "open-meteo", "tileserver-gl"]:
        assert [service["image"] for service in stacks[slug].values()] == [additions[slug]["image"]], slug
    martin = stacks["martin"]
    assert martin["martin"]["image"] == additions["martin"]["image"]
    assert martin["db"]["image"].startswith("postgis/postgis:18-") and martin["db"]["platform"] == "linux/amd64"
    assert martin["db"]["volumes"] == ["database:/var/lib/postgresql"]
    assert martin["martin"]["depends_on"]["db"]["condition"] == "service_healthy"
    assert "AMD64 only" in additions["martin"]["description"] and "AVX2" in additions["open-meteo"]["description"]


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_map_batch_resolves_regions_profiles_and_credentials(tmp_path, additions):
    values = {slug: env_for(additions[slug]) for slug in MAP_SLUGS}
    osrm = resolved_stack(tmp_path, additions, "osrm")["services"]
    assert osrm["download"]["environment"]["OSRM_PBF_URL"] == EXAMPLES["OSRM_PBF_URL"]
    assert osrm["prepare"]["environment"]["OSRM_PROFILE"] == "car"
    assert osrm["osrm"]["command"] == ["osrm-routed", "--algorithm", "mld", "/data/region.osrm"]
    download = osrm["download"]["command"][2].replace("$$", "$")
    prepare = osrm["prepare"]["command"][2].replace("$$", "$")
    # Each job skips its work only when the marker records the current URL or profile.
    assert '[ "$(cat region.url 2>/dev/null)" = "$OSRM_PBF_URL" ]' in download
    assert 'wget -O region.osm.pbf.part "$OSRM_PBF_URL"' in download and "rm -f region.osm.pbf region.ready" in download
    assert '[ "$(cat region.ready)" = "$OSRM_PROFILE" ]' in prepare
    assert prepare.index('osrm-extract -p "/opt/$OSRM_PROFILE.lua" region.osm.pbf') < prepare.index(
        "osrm-partition region.osrm") < prepare.index("osrm-customize region.osrm") < prepare.index("> region.ready")
    valhalla = resolved_stack(tmp_path, additions, "valhalla")["services"]["valhalla"]["environment"]
    assert valhalla["tile_urls"] == EXAMPLES["VALHALLA_PBF_URL"] and valhalla["server_threads"] == ""
    assert (valhalla["use_tiles_ignore_pbf"], valhalla["build_elevation"], valhalla["serve_tiles"]) == (
        "True", "False", "True")
    meteo = resolved_stack(tmp_path, additions, "open-meteo")["services"]["open-meteo"]["environment"]
    assert meteo == {"REMOTE_DATA_DIRECTORY": "https://openmeteo.s3.amazonaws.com/data/", "CACHE_SIZE": "8GB"}
    tileserver = resolved_stack(tmp_path, additions, "tileserver-gl")["services"]["tileserver"]
    assert tileserver["environment"]["TILESERVER_GL_ALLOWED_HOSTS"] == "localhost,127.0.0.1"
    assert "http://127.0.0.1:8080/health" in tileserver["healthcheck"]["test"][-1]
    martin = resolved_stack(tmp_path, additions, "martin")["services"]
    password = values["martin"]["MARTIN_DB_PASSWORD"]
    database = martin["db"]["environment"]
    assert (database["POSTGRES_DB"], database["POSTGRES_USER"], database["POSTGRES_PASSWORD"]) == ("martin", "martin", password)
    assert martin["martin"]["command"] == ["--webui", "enable-for-all", f"postgres://martin:{password}@db/martin", "/files"]
    assert {volume["source"] for volume in martin["martin"]["volumes"]} == {"files"}


NVR_IOT_SLUGS = ["viseron", "kerberos-agent", "openremote", "fhem", "tasmoadmin"]


def test_nvr_iot_batch_pins_images_and_limits_ports(additions):
    stacks = {slug: yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))["services"]
              for slug in NVR_IOT_SLUGS}
    for slug, services in stacks.items():
        for name, service in services.items():
            assert ":" in service["image"] and not service["image"].endswith(":latest"), (slug, name)
            for key in ["build", "privileged", "cap_add", "devices", "network_mode", "ipc", "pid", "user"]:
                assert key not in service, (slug, name, key)
            assert all(isinstance(volume, str) and not volume.startswith(("/", ".", "~", "$"))
                       for volume in service.get("volumes", [])), (slug, name)
    published = {slug: {name: service["ports"] for name, service in services.items() if service.get("ports")}
                 for slug, services in stacks.items()}
    assert published == {
        "viseron": {"viseron": ["127.0.0.1:${VISERON_PORT:-8888}:8888"]},
        "kerberos-agent": {"agent": ["127.0.0.1:${KERBEROS_PORT:-8080}:80"]},
        # Only the proxy is public: HTTP for Let's Encrypt, HTTPS, and MQTT over TLS.
        "openremote": {"proxy": ["80:80", "443:443", "8883:8883"]},
        "fhem": {"fhem": ["127.0.0.1:${FHEM_PORT:-8083}:8083"]},
        "tasmoadmin": {"tasmoadmin": ["127.0.0.1:${TASMOADMIN_PORT:-8080}:80"]},
    }
    for slug in ["kerberos-agent", "fhem", "tasmoadmin"]:
        assert [service["image"] for service in stacks[slug].values()] == [additions[slug]["image"]], slug
    viseron = stacks["viseron"]
    assert viseron["viseron"]["image"] == additions["viseron"]["image"]
    assert viseron["init"]["restart"] == "no" and viseron["init"]["volumes"] == ["config:/config"]
    assert viseron["viseron"]["depends_on"]["init"]["condition"] == "service_completed_successfully"
    assert viseron["viseron"]["shm_size"] == "1024mb"
    openremote = stacks["openremote"]
    assert openremote["manager"]["image"] == additions["openremote"]["image"]
    assert [service["image"].split(":")[0] for service in openremote.values()] == [
        "openremote/proxy", "openremote/postgresql", "openremote/keycloak", "openremote/manager"]
    assert openremote["proxy"]["depends_on"]["manager"]["condition"] == "service_healthy"
    assert openremote["manager"]["depends_on"]["keycloak"]["condition"] == "service_healthy"
    assert openremote["keycloak"]["depends_on"]["postgresql"]["condition"] == "service_healthy"
    assert openremote["postgresql"]["volumes"] == ["postgresql-data:/var/lib/postgresql/data"]
    secrets = {slug: {spec["name"] for spec in additions[slug]["env"] if "PASSWORD" in spec["name"]}
               for slug in NVR_IOT_SLUGS}
    assert secrets == {"viseron": set(), "kerberos-agent": {"KERBEROS_PASSWORD"},
                       "openremote": {"OPENREMOTE_ADMIN_PASSWORD", "OPENREMOTE_DB_PASSWORD"},
                       "fhem": set(), "tasmoadmin": set()}
    assert all("default" not in spec for slug in NVR_IOT_SLUGS for spec in additions[slug]["env"]
               if "PASSWORD" in spec["name"])


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_nvr_iot_batch_resolves_logins_hosts_and_starting_config(tmp_path, additions):
    values = {slug: env_for(additions[slug]) for slug in NVR_IOT_SLUGS}
    viseron = resolved_stack(tmp_path, additions, "viseron")["services"]
    assert viseron["viseron"]["environment"] == {"TZ": "Etc/UTC"}
    script = viseron["init"]["command"][2]
    # The starting configuration is written only once, so later edits survive redeploys.
    assert script.index("if [ -f /config/config.yaml ]; then exit 0; fi") < script.index("cat > /config/config.yaml")
    starting = yaml.safe_load(script.split("<<'EOF'\n", 1)[1].split("\nEOF", 1)[0])
    assert starting == {"webserver": {"auth": None}}
    agent = resolved_stack(tmp_path, additions, "kerberos-agent")["services"]["agent"]
    assert agent["environment"] == {"AGENT_USERNAME": "admin",
                                    "AGENT_PASSWORD": values["kerberos-agent"]["KERBEROS_PASSWORD"]}
    assert {volume["target"] for volume in agent["volumes"]} == {
        "/home/agent/data/config", "/home/agent/data/recordings"}
    openremote = resolved_stack(tmp_path, additions, "openremote")["services"]
    admin = values["openremote"]["OPENREMOTE_ADMIN_PASSWORD"]
    database = values["openremote"]["OPENREMOTE_DB_PASSWORD"]
    assert openremote["proxy"]["environment"] == {"DOMAINNAMES": "iot.example.com", "LE_EMAIL": ""}
    assert openremote["postgresql"]["environment"] == {"POSTGRES_PASSWORD": database}
    assert openremote["keycloak"]["environment"] == {
        "KC_DB_PASSWORD": database, "KC_BOOTSTRAP_ADMIN_PASSWORD": admin,
        "KC_HOSTNAME": "https://iot.example.com/auth"}
    assert openremote["manager"]["environment"] == {
        "OR_ADMIN_PASSWORD": admin, "OR_DB_PASSWORD": database, "OR_HOSTNAME": "iot.example.com"}
    fhem = resolved_stack(tmp_path, additions, "fhem")["services"]["fhem"]
    assert fhem["environment"] == {"TZ": "Etc/UTC"}
    assert [volume["target"] for volume in fhem["volumes"]] == ["/opt/fhem"]
    tasmoadmin = resolved_stack(tmp_path, additions, "tasmoadmin")["services"]["tasmoadmin"]
    assert "environment" not in tasmoadmin
    assert [volume["target"] for volume in tasmoadmin["volumes"]] == ["/data"]


VOIP_SLUGS = ["mikopbx", "routr", "sipcapture-homer", "teamspeak", "livekit"]


def test_voip_batch_pins_images_and_limits_ports(additions):
    stacks = {slug: yaml.safe_load((ROOT / additions[slug]["compose"]).read_text(encoding="utf-8"))["services"]
              for slug in VOIP_SLUGS}
    for slug, services in stacks.items():
        for name, service in services.items():
            assert ":" in service["image"] and not service["image"].endswith(":latest"), (slug, name)
            for key in ["build", "privileged", "cap_add", "devices", "ipc", "pid", "user"]:
                assert key not in service, (slug, name, key)
            assert all(isinstance(volume, str) and not volume.startswith(("/", ".", "~", "$"))
                       for volume in service.get("volumes", [])), (slug, name)
    # MikoPBX alone uses host networking, as its documentation recommends for SIP and RTP.
    assert {(slug, name) for slug, services in stacks.items() for name, service in services.items()
            if "network_mode" in service} == {("mikopbx", "mikopbx")}
    assert stacks["mikopbx"]["mikopbx"]["network_mode"] == "host"
    published = {slug: {name: service["ports"] for name, service in services.items() if service.get("ports")}
                 for slug, services in stacks.items()}
    assert published == {
        "mikopbx": {},
        "routr": {"routr": ["5060:5060/udp", "5060:5060/tcp", "127.0.0.1:${ROUTR_API_PORT:-51907}:51907"]},
        "sipcapture-homer": {"homer": ["127.0.0.1:${HOMER_PORT:-9080}:8080", "9060:9060/udp", "9060:9060/tcp"]},
        "teamspeak": {"teamspeak": ["9987:9987/udp", "30033:30033", "127.0.0.1:${TEAMSPEAK_QUERY_PORT:-10011}:10011"]},
        "livekit": {"livekit": ["127.0.0.1:${LIVEKIT_PORT:-7880}:7880", "7881:7881", "7882:7882/udp"]},
    }
    for slug in ["mikopbx", "sipcapture-homer", "teamspeak", "livekit"]:
        assert [service["image"] for service in stacks[slug].values()] == [additions[slug]["image"]], slug
    homer = stacks["sipcapture-homer"]["homer"]
    assert homer["cap_drop"] == ["ALL"] and homer["security_opt"] == ["no-new-privileges:true"]
    assert homer["working_dir"] == "/data/homer"
    routr = stacks["routr"]
    assert routr["routr"]["image"] == additions["routr"]["image"]
    assert [service["image"].split(":")[0] for service in routr.values()] == [
        "alpine", "postgres", "fonoster/routr-pgdata-migrations", "fonoster/routr-one"]
    assert routr["migrations"]["image"].split(":")[1] == routr["routr"]["image"].split(":")[1]
    assert routr["init"]["restart"] == routr["migrations"]["restart"] == "no"
    assert routr["migrations"]["depends_on"]["postgres"]["condition"] == "service_healthy"
    assert {name: dependency["condition"] for name, dependency in routr["routr"]["depends_on"].items()} == {
        "init": "service_completed_successfully", "migrations": "service_completed_successfully"}
    assert routr["routr"]["volumes"] == ["config:/config:ro", "certs:/etc/routr/certs"]
    assert routr["postgres"]["volumes"] == ["database:/var/lib/postgresql/data"]
    secrets = {slug: {spec["name"] for spec in additions[slug]["env"]
                      if re.search(r"PASSWORD|SECRET|(?:^|_)KEY$", spec["name"])} for slug in VOIP_SLUGS}
    assert secrets == {"mikopbx": {"MIKOPBX_ADMIN_PASSWORD"}, "routr": {"ROUTR_API_KEY", "ROUTR_DB_PASSWORD"},
                       "sipcapture-homer": set(), "teamspeak": set(),
                       "livekit": {"LIVEKIT_API_KEY", "LIVEKIT_API_SECRET"}}
    assert all("default" not in spec for slug in VOIP_SLUGS for spec in additions[slug]["env"]
               if spec["name"] in secrets[slug] | {"TEAMSPEAK_LICENSE", "ROUTR_EXTERNAL_ADDRESS", "LIVEKIT_NODE_IP"})


@pytest.mark.skipif(COMPOSE is None, reason="Docker Compose config CLI is not installed")
def test_voip_batch_resolves_logins_addresses_and_starting_config(tmp_path, additions):
    values = {slug: env_for(additions[slug]) for slug in VOIP_SLUGS}
    mikopbx = resolved_stack(tmp_path, additions, "mikopbx")["services"]["mikopbx"]
    # The web password replaces admin/admin, and SSH never accepts the image's root/admin password.
    assert mikopbx["environment"] == {
        "WEB_ADMIN_PASSWORD": values["mikopbx"]["MIKOPBX_ADMIN_PASSWORD"], "WEB_PORT": "8080",
        "WEB_HTTPS_PORT": "8443", "SSH_PORT": "2223", "SSH_DISABLE_SSH_PASSWORD": "1"}
    assert [volume["target"] for volume in mikopbx["volumes"]] == ["/cf", "/storage"]
    routr = resolved_stack(tmp_path, additions, "routr")["services"]
    database = values["routr"]["ROUTR_DB_PASSWORD"]
    url = f"postgresql://routr:{database}@postgres:5432/routr?schema=public"
    assert routr["postgres"]["environment"] == {
        "POSTGRES_DB": "routr", "POSTGRES_USER": "routr", "POSTGRES_PASSWORD": database}
    assert routr["migrations"]["environment"] == {"DATABASE_URL": url}
    assert routr["routr"]["environment"] == {
        "CONFIG_PATH": "/config/routr.yaml", "DATABASE_URL": url, "ROUTR_API_KEY": values["routr"]["ROUTR_API_KEY"],
        "ROUTR_EXTERNAL_ADDRESS": "192.0.2.10"}
    # Compose turns $$ into $; the script itself never expands the placeholder.
    script = routr["init"]["command"][2].replace("$$", "$")
    assert script.index("if [ -f /config/routr.yaml ]; then exit 0; fi") < script.index("cat > /config/routr.yaml")
    starting = yaml.safe_load(script.split("<<'EOF'\n", 1)[1].split("\nEOF", 1)[0])
    assert starting == {"apiVersion": "v3", "kind": "Routr", "ref": "routr-one", "spec": {
        "edgeport": {"externalAddrs": ["${ROUTR_EXTERNAL_ADDRESS}"],
                     "transport": [{"protocol": "udp", "port": 5060}, {"protocol": "tcp", "port": 5060}]},
        "data": {"backend": "postgres", "url": "secret://env/DATABASE_URL",
                 "apiKeys": ["secret://env/ROUTR_API_KEY"]}}}
    homer = resolved_stack(tmp_path, additions, "sipcapture-homer")["services"]["homer"]["environment"]
    assert homer["HOMER_STORAGE_DUCKLAKE_COMPACTION_RETENTION_DAYS"] == "30"
    assert homer["HOMER_STORAGE_DUCKLAKE_TUNING_MEMORY_LIMIT"] == "4GB"
    assert homer["HOMER_INGEST_HTTP_ENABLE"] == "false"
    # No fixed admin password: Homer generates one on the first start.
    assert not any("PASSWORD" in key or "S3" in key for key in homer)
    assert {key: value for key, value in homer.items() if key.endswith("_PATH")} == {
        "HOMER_STORAGE_DUCKLAKE_CATALOG_PATH": "/data/homer/homer_catalog.sqlite",
        "HOMER_STORAGE_DUCKLAKE_DATA_PATH": "/data/homer/parquet",
        "HOMER_NODE_DUCKLAKE_VOLUMES_0_CATALOG_PATH": "/data/homer/homer_catalog.sqlite",
        "HOMER_NODE_DUCKLAKE_VOLUMES_0_PATH": "/data/homer/parquet",
        "HOMER_COORDINATOR_HTTP_SERVER_STATIC_PATH": "/usr/local/homer-core/dist",
        "HOMER_COORDINATOR_SETTINGS_DB_PATH": "/data/homer/homer_settings.duckdb"}
    teamspeak = resolved_stack(tmp_path, additions, "teamspeak")["services"]["teamspeak"]
    assert teamspeak["environment"] == {"TS3SERVER_LICENSE": "accept"}
    assert [volume["target"] for volume in teamspeak["volumes"]] == ["/var/ts3server"]
    livekit = resolved_stack(tmp_path, additions, "livekit")["services"]["livekit"]
    assert livekit["environment"] == {
        "LIVEKIT_KEYS": "APIdockyard: " + values["livekit"]["LIVEKIT_API_SECRET"],
        "NODE_IP": "192.0.2.10", "UDP_PORT": "7882"}
    assert yaml.safe_load(livekit["environment"]["LIVEKIT_KEYS"]) == {
        "APIdockyard": values["livekit"]["LIVEKIT_API_SECRET"]}
    assert "volumes" not in livekit
