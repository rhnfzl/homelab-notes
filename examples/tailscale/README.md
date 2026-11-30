# Share a test service with Tailscale Serve

Run a disposable web service on the Tailscale container's loopback interface. Start by checking the service inside Docker without joining a tailnet. A tailnet is a private group of enrolled Tailscale devices.

You need Docker and Docker Compose. Run commands from this directory.

## Rehearse without an account

```sh
docker compose config --quiet
docker compose up -d
docker compose exec -T tailscale tailscale status --json
docker compose exec -T tailscale wget -T 3 -qO- http://127.0.0.1:8080/
```

On a fresh node state volume, expect `NeedsLogin` as the daemon's backend state. The local request should return `Private web origin reached.` Retry after startup if the socket or the origin is still unavailable.

The origin shares the Tailscale container's network namespace. Its port is reachable by the daemon on loopback. This example publishes zero host ports and uses no TUN device. The offline bridge has no external route.

## Enroll in a test tailnet

This optional stage requires an account, a test tailnet, and an enrolled test client. Its policy should permit your test client to reach the test node's HTTP port. Keep the test node outside the policy for other services. The network override allows the daemon to contact Tailscale.

Stop the offline stack first so Compose can recreate its network:

```sh
docker compose down
docker compose -f compose.yaml -f connect.compose.yaml config --quiet
docker compose -f compose.yaml -f connect.compose.yaml up -d
docker compose -f compose.yaml -f connect.compose.yaml exec tailscale \
  tailscale up --hostname=homelab-serve-demo --accept-dns=false --accept-routes=false
```

Complete sign-in with the test account. Keep sign-in links private. Then share the origin inside the tailnet:

```sh
docker compose -f compose.yaml -f connect.compose.yaml exec tailscale \
  tailscale serve --bg --http=80 http://127.0.0.1:8080
docker compose -f compose.yaml -f connect.compose.yaml exec tailscale \
  tailscale serve status
```

Open the address shown by Serve from the allowed enrolled client and check for the fixture text. Check that a client excluded by the test policy cannot reach it. Serve uses tailnet access. This exercise does not enable Funnel, subnet routing, or an exit node.

## Stop

For the account stage, disable Serve, log out, and stop the containers.

```sh
docker compose -f compose.yaml -f connect.compose.yaml exec tailscale tailscale serve --http=80 off
docker compose -f compose.yaml -f connect.compose.yaml exec tailscale tailscale logout
docker compose -f compose.yaml -f connect.compose.yaml down
```

For the offline stage, `docker compose down` is enough. After reviewing what it removes, add `--volumes` to discard the example's node state. Remove the test node in the tailnet admin console if it remains listed.

## Verification and scope

I tested the offline daemon state and verified the fixture over the shared loopback on Docker Desktop ARM64. I also checked the merged Compose configuration for the account stage. Enrollment, Serve access, and a tailnet policy decision require the account stage. I did not run those steps.

[Network paths guide](../../docs/runbooks/network-paths.md#tailscale) · [Tailscale userspace networking](https://tailscale.com/docs/concepts/userspace-networking) · [Tailscale Serve command](https://tailscale.com/docs/reference/tailscale-cli/serve)
