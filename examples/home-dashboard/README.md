# Build a service directory with status checks

Open a small directory with service links and check what changes when a service stops. My primary Home Dashboard is a custom app with rendered service data. This exercise uses original example code and a synthetic directory to demonstrate that role. The [Homepage example](../homepage/README.md) uses the separate fallback product.

## Start

You need Docker, Docker Compose with `up --wait`, a browser, and `curl`. Run from this directory:

```sh
docker compose config --quiet
docker compose up -d --wait --wait-timeout 30
```

Open <http://127.0.0.1:13006/>. **Feed reader** shows **Available** when the synthetic origin answers. **Recovery notes** shows **No check** because its card is only a link. Both links use reserved example names.

The proxy-free status check only requests its own fixture over Docker's service network. Changing a card's link does not change the probe target. The dashboard listens on a loopback host port. The fixture has no host port.

## Test a missing service

```sh
curl -fsS --max-time 5 http://127.0.0.1:13006/ | grep 'data-status='
docker compose stop fixture
curl -fsS --max-time 5 http://127.0.0.1:13006/ | grep 'data-status='
docker compose start fixture
curl -fsS --max-time 5 http://127.0.0.1:13006/ | grep 'data-status='
```

The checked card changes from **Available** to **Unavailable**, then back to **Available**. Retry the last request if the fixture is still starting. The link-only card remains unchecked. The directory remains reachable even while its checked service is down.

## Edit and stop

Edit `directory.json` to name roles and add links. Use HTTPS subdomains of `example.test`. Set `check_fixture` only for cards that should show the fixture state. Recreate the dashboard to read the changed file.

```sh
docker compose up -d --force-recreate --wait --wait-timeout 30 dashboard
docker compose down
```

The project uses read-only files and has no persistent container volume. Its configuration includes no credentials, captured responses, or service data from the primary dashboard.

## Verification and scope

I tested startup, both card types, the Host header restriction, fixture failure and recovery, and teardown on Docker Desktop ARM64. The exercise covers the status directory pattern. It does not deploy my primary dashboard code or implement all of its checks.

See the [network paths guide](../../docs/runbooks/network-paths.md#home-dashboard-and-homepage).
