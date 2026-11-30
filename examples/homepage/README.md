# Build a local service directory with Homepage

Open a dashboard of synthetic service links so you can find apps and operations notes in one place. The example uses Homepage, the fallback dashboard I run. My primary Home Dashboard uses its own implementation and private service data. This exercise reproduces the directory role with original Homepage settings.

## Start

You need Docker, Docker Compose, a browser, and `curl`. Run these commands from this directory.

```sh
docker compose config --quiet
docker compose up -d
```

Open <http://127.0.0.1:13005>. Look for **Lab service directory**, then check the **Reading** and **Operations** groups. The links use reserved fixture names. They stand in for the service pages you would add to your own directory.

Homepage reads the tracked YAML from read-only mounts. It writes generated defaults and logs in a temporary filesystem. This configuration has no Docker socket, service credentials, or live checks.

## Verify and edit

```sh
curl -fsS --max-time 5 http://127.0.0.1:13005/ | grep -Fq 'Lab service directory'
curl -sS --max-time 5 -o /dev/null -w '%{http_code}\n' \
  -H 'Host: unmatched.example.test' http://127.0.0.1:13005/
```

The first check succeeds with no output. The second prints `400` because its Host header is outside the allowlist. Retry if the app is still starting.

Edit `config/services.yaml` to add a card. Recreate the container if your editor replaces the mounted file.

```sh
docker compose up -d --force-recreate
```

Keep the published port on loopback for this rehearsal. Treat the Host allowlist as a request check. Put remote instances behind your own access controls.

## Stop

```sh
docker compose down
```

I tested the dashboard title and synthetic card links, rejection of an unmatched Host header, and teardown. The test used the official Homepage container on Docker Desktop ARM64. No primary Home Dashboard code, widgets, links, or deployment files are required.

[Service catalogue](../../catalogue/README.md#platform-network-and-access) · [Homepage Docker setup](https://gethomepage.dev/installation/docker/) · [Homepage service configuration](https://gethomepage.dev/configs/services/)
