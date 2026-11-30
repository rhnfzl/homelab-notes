# Find where a network request fails

I check the path a request takes before changing a proxy, a tunnel, or a firewall. Each path has its own checks. Use the same client for each check so the results are comparable.

## AdGuard Home and Unbound

AdGuard Home applies DNS filtering and answers local DNS records. It uses Unbound for upstream resolution. I check these two parts separately when a name stops resolving. [AdGuard Home](https://github.com/AdguardTeam/AdGuardHome) and [Unbound](https://github.com/NLnetLabs/unbound).

1. From an affected client, query AdGuard Home for an expected local name. For a drill, add `fixture.example.test` with the address `192.0.2.20` to a disposable resolver.
2. Query a known external test name through AdGuard Home. Check its query log for the filter decision and DNS response code.
3. If the query passes filtering and fails upstream, test the external name on Unbound from its host. Check whether Unbound returns an answer before changing AdGuard Home.

The local fixture should return `192.0.2.20`. A successful DNS response only proves the client has an address. Use the relevant path below to check whether the app answers.

The [DNS example](../../examples/dns-resolver/README.md) checks filtering and forwarding inside Docker without changing the host resolver.

## NGINX Proxy Manager

NGINX Proxy Manager matches a request's hostname to an app and handles TLS for proxy hosts. Check the app from the proxy's network first. Then request the same app through the proxy and compare the response with the expected page or redirect. [NGINX Proxy Manager](https://github.com/NginxProxyManager/nginx-proxy-manager).

If the app works directly, check the request hostname, the configured upstream, and the certificate presented by the proxy. Include a WebSocket or streaming check when the app uses one. Keep the management UI on a separate access path.

## Cloudflare Tunnel

`cloudflared` makes an outbound connection to Cloudflare and forwards requests for configured hostnames to their origins. A connected tunnel confirms the connector can reach Cloudflare. An app check must also test the origin and the intended authentication flow. [Cloudflare Tunnel](https://github.com/cloudflare/cloudflared).

Cloudflare Access applies the sign-in policy on routes that use it. The tunnel carries the request to the origin. DNS, access checks, tunnel transport, and proxy routing can fail separately.

For a rehearsal, use a disposable origin with a single test page. Open `app.example.test` in an allowed browser, then check that a signed-out browser meets the test access policy. For a supported service client, use a separate test policy and verify that a client without access fails. For a private DNS route, query the local resolver and check the proxy or origin from the same client. These example paths use different access rules.

## Tailscale

Tailscale gives authorized clients a private network path. I check peer connectivity from an enrolled client first, then request the target service over that path. Follow with a client that lacks access and confirm the request is denied. A connected peer and an allowed application request are separate results. [Tailscale](https://github.com/tailscale/tailscale).

## MQTT bridge

Mosquitto delivers health messages by topic. The MQTT bridge prepares selected readings for Home Assistant and sends the updates through the broker. In an isolated rehearsal, publish a synthetic message on a dedicated test topic. Check that the broker delivers it and that the intended consumer receives the expected update. [Mosquitto](https://github.com/eclipse-mosquitto/mosquitto) and [health data checks](health-data.md).

With test clients, check that an unrelated topic stays outside the route. Send the same sample twice if you need to test how the consumer handles duplicates. Keep fixture topics apart from topics that trigger devices or notifications.

## Home Assistant

When an MQTT-backed Home Assistant entity becomes unavailable, check the broker connection in the MQTT integration. Then check the entity's state and its update time. In an isolated instance, send a harmless test update and confirm Developer Tools shows it. Check automation triggers after the entity updates. [Home Assistant MQTT integration](https://github.com/home-assistant/home-assistant.io/blob/current/source/_integrations/mqtt.markdown).

The [Home Assistant sensor example](../../examples/mqtt-bridge/home-assistant.md) sends a synthetic reading through the broker to an entity.

## Home Dashboard and Homepage

I use Home Dashboard to launch services. Homepage provides a fallback. If a tile fails, open its destination from the same client. A working destination points to the tile or its health check. A failing destination sends me back to DNS, the proxy, or the service itself.

The addresses and checks on this page are illustrative. I have not run these rehearsals against the house network for this guide.
