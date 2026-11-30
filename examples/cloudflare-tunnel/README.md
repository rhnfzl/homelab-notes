# Validate a Cloudflare Tunnel route

Check that an example hostname matches its intended origin and that unknown hosts match a fallback rule. The default exercise runs a local HTTP origin and a network-free Cloudflare Tunnel configuration check. It needs Docker and Docker Compose 2.33.1 or later.

## Validate without an account

Run from this directory:

```sh
docker compose --profile connect --profile tools config --quiet
docker compose run --rm validate
docker compose run --rm validate tunnel --config /example/ingress.yaml \
  ingress rule https://tunnel.example.test
docker compose run --rm validate tunnel --config /example/ingress.yaml \
  ingress rule https://unmatched.example.test
```

The first invocation of `validate` reports a valid configuration. The named route should match the example origin. The unmatched route should match the `http_status:404` fallback.

Start the origin and verify it inside the isolated network:

```sh
docker compose up -d origin
docker compose exec -T origin wget -T 3 -qO- http://origin.example.test:8080
```

Look for `Tunnel origin reached.`. No port is published to the host.

## Connect a disposable account tunnel

This optional stage requires a Cloudflare account and a domain in that account. It changes cloud resources. Use a disposable tunnel and a hostname you control. The connector uses a remotely managed tunnel, whose route comes from Cloudflare. The local `ingress.yaml` serves only the offline rule exercise.

1. Create a remotely managed tunnel in Cloudflare. Configure an Access policy for your test identity before routing the hostname.
2. Add the test hostname as a published application. Set its service URL to `http://origin.example.test:8080`.
3. Save the connector token in the ignored token file. Keep its value out of shell history and Git.

```sh
umask 077
mkdir -p .secrets
"${EDITOR:-vi}" .secrets/tunnel-token
export DEMO_UID="$(id -u)" DEMO_GID="$(id -g)"
docker compose --profile connect up -d
```

Put only the token into the file. The connector mounts it read-only and reads it with `--token-file`. The configured user matches the file owner. The connector alone has an uplink network. The origin stays on the internal network.

Check that the connector status is healthy in Cloudflare. From an allowed identity, expect the fixture page. From a signed-out session, expect Access to request authentication or deny the request. Keep the route, token and connector logs private.

## Stop

```sh
docker compose --profile connect down
```

If you ran the account stage, remove its test hostname and connector in Cloudflare. Revoke the test token and remove its local file.

I ran the Compose configuration check, ingress validation, both rule matches, and the local origin check on Docker Desktop ARM64. I have not created a tunnel or tested Access or edge routing with an account.

[Network paths guide](../../docs/runbooks/network-paths.md#cloudflare-tunnel) · [Cloudflare Tunnel setup](https://developers.cloudflare.com/tunnel/get-started/) · [Run parameters](https://developers.cloudflare.com/tunnel/reference/run-parameters/) · [Local configuration reference](https://developers.cloudflare.com/tunnel/features/locally-managed-tunnels/configuration-file/)
