# Filter DNS with AdGuard Home and Unbound

Run two small DNS services in Docker and see where filtering happens. AdGuard Home blocks one fixture name. It forwards the allowed name to Unbound, which serves a local record.

This example uses an internal Docker network and publishes zero host ports. Run the queries from inside the project. Leave your router and workstation DNS settings as they are.

## Start

You need Docker and Docker Compose with support for `up --wait`. The first build downloads the official AdGuard Home image and installs Unbound and `dig` from Alpine Linux packages. The runtime uses only reserved addresses and example names.

Run from this directory:

```sh
docker compose config --quiet
docker compose up --build -d --wait --wait-timeout 45
docker compose ps
```

Both services should show `healthy`. The checks use the same allowed fixture over each service's local DNS socket.

## Check forwarding and filtering

Query the allowed name through AdGuard Home over UDP and TCP. Both commands should print `198.51.100.10`. Only Unbound has this record.

```sh
docker compose exec -T unbound dig @adguard -p 5353 \
  allowed.example.test. A +short +tries=1 +time=2
docker compose exec -T unbound dig @adguard -p 5353 \
  allowed.example.test. A +tcp +short +tries=1 +time=2
```

Now query the blocked name directly through Unbound and then through AdGuard Home.

```sh
docker compose exec -T unbound dig @127.0.0.1 -p 5353 \
  blocked.example.test. A +short +tries=1 +time=2
docker compose exec -T unbound dig @adguard -p 5353 \
  blocked.example.test. A +noall +comments +tries=1 +time=2
```

Unbound returns `198.51.100.20`. AdGuard Home returns `NXDOMAIN` with zero answers. The difference shows that AdGuard Home applied the filter while Unbound retained the record.

The fixture zone is local to Unbound. An out-of-zone query receives `REFUSED` instead of starting a public DNS lookup.

```sh
docker compose exec -T unbound dig @adguard -p 5353 \
  outside.example.org. A +noall +comments +tries=1 +time=2
```

## Change a fixture or stop

Edit a local record in `unbound.conf` or a rule in `AdGuardHome.yaml`. Keep the allowed fixture and update the health checks if you change its answer. Rebuild and recreate the services to load edits:

```sh
docker compose up --build -d --force-recreate --wait --wait-timeout 45
```

AdGuard Home copies the fixture to worker memory because it writes configuration during startup. The template mount stays read-only. The management UI listens on container loopback and has no exposed port or login.

Stop the two test containers and remove their network:

```sh
docker compose down
```

## Verification and scope

Tested with Docker Desktop on ARM64 using AdGuard Home 1.0.0 and Alpine's Unbound 1.25.2 package. The checks covered Compose parsing, both health checks, DNS over UDP and TCP, the direct and filtered answers, refusal outside the fixture zone, and teardown. The example checks local DNS forwarding and filtering. Public recursion, DNSSEC validation, and client DNS rollout are outside this rehearsal.

The [network paths guide](../../docs/runbooks/network-paths.md#adguard-home-and-unbound) shows how the two services fit into the lab. [AdGuard Home Docker documentation](https://adguard-dns.io/kb/adguard-home/docker/) · [AdGuard Home configuration](https://github.com/AdguardTeam/AdGuardHome/wiki/Configuration) · [Unbound manual](https://nlnetlabs.nl/documentation/unbound/unbound.conf/)
