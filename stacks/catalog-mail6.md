# Mailu–addy.io setup guide

These two entries add Compose stacks for running mail on your own domains: the
Mailu mail server and the addy.io anonymous forwarding service. Images are
referenced by reviewed tags and provide AMD64 and ARM64 manifests. Registry
manifests, official website titles, logos and documentation links were checked
on 2026-12-16. No Docker engine was available during verification: checks
cover the generated feed, PHP MCP plans and the Docker Compose configuration
parser. Mail delivery, certificates and spam filtering were not tested.

Both stacks publish SMTP port 25 on every host address, because other mail
servers must reach it. Many home and cloud connections block port 25 or lack a
reverse DNS record; check with your provider before deploying. Set up the DNS
records before the first start: an A record for the mail host, an MX record for
each domain, a PTR record for the IP address, and SPF, DKIM and DMARC records
once the keys exist.

Supply every required variable before deployment. Generate secrets with
`openssl rand -hex 32` unless the variable says otherwise. Database passwords
and the Mailu administrator password apply only when the volumes or the account
are created; later changes to those variables have no effect.

| Application | First start and persistent data | Official reference |
| --- | --- | --- |
| Mailu | The admin container creates `MAILU_ADMIN_USER@MAILU_DOMAIN` if it is missing. Let's Encrypt needs public port 80 on the first host name. Generate DKIM keys in the admin interface at `/admin` and publish the records it shows. Webmail is at `/webmail`. The stack uses the fixed network `192.168.203.0/24` and the resolver address `192.168.203.254`; change both if the subnet is in use. Back up the data, mail, dkim and certs volumes. | [Compose setup](https://mailu.io/2024.06/compose/setup.html), [configuration](https://mailu.io/2024.06/configuration.html), [DNS](https://mailu.io/2024.06/dns.html) |
| addy.io | Register the administrator username first, then disable sign-up. Generate a DKIM key in the container and restart; Rspamd, which signs mail and handles anonymous replies, starts once the key exists. The web interface stays on host loopback. Back up the data and database volumes. | [Docker image](https://github.com/anonaddy/docker), [self-hosting](https://addy.io/self-hosting/) |

Four other candidates were left out:

- SimpleLogin: the official self-hosting guide installs and configures Postfix
  on the host.
- Postal: it is installed with its own installer, and its Compose file uses host
  networking.
- Mox: it needs an interactive quickstart before the first start, and its
  Compose file uses host networking.
- Maddy: it does not start until TLS certificate files are copied into its
  volume by hand, has no official logo, and its website was unreachable during
  verification.

## Manual setup commands

Run these on the Docker host:

```sh
# Mailu administrator password: letters and digits only.
openssl rand -hex 16

# addy.io application key.
echo "base64:$(openssl rand -base64 32)"

# addy.io DKIM key; publish the TXT record, then restart the container.
docker exec CONTAINER gen-dkim
docker exec CONTAINER cat /data/dkim/example.com.txt
docker restart CONTAINER
```

Replace `CONTAINER` with the addy.io container listed by `docker ps`, and
`example.com` with `ADDY_DOMAIN`.

These templates create new deployments. They do not upgrade or migrate existing
application volumes.
