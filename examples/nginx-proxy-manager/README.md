# Route a local request with NGINX Proxy Manager

Send a request for a fixture hostname to NGINX Proxy Manager and check that it reaches the intended app. The admin page and test HTTP listener both bind to loopback. The origin has no host port.

## Start and add a route

You need Docker, Docker Compose, a browser, and `curl`. Run from this directory:

```sh
docker compose config --quiet
docker compose up -d
```

1. Open <http://127.0.0.1:18086>. On first launch, use the setup form to create a disposable administrator.
2. Use a fictional email such as `operator@proxy.example.test`. Generate a unique password for this test.
3. Open **Hosts**, **Proxy Hosts**, then **Add Proxy Host**.
4. Add `proxy.example.test` as the domain, choose `http`, and forward to host `origin` on port `8080`.
5. Save the route. Wait for NGINX to reload.

The hostname selects the route at NGINX. The Compose service name `origin` identifies the destination inside Docker.

## Check the request

```sh
curl -fsS --max-time 5 -H 'Host: proxy.example.test' http://127.0.0.1:18085/
curl -sS --max-time 5 -H 'Host: unmatched.example.test' http://127.0.0.1:18085/
```

The first response should contain `Proxy fixture reached.` The second should omit it. This checks hostname routing without changing local DNS. If the first response is the default page, wait a few seconds and repeat it after the reload.

Check that the route survives a restart:

```sh
docker compose restart proxy
curl -fsS --max-time 5 -H 'Host: proxy.example.test' http://127.0.0.1:18085/
```

Wait for the admin page to answer before running the final request. The fixture should still respond because the proxy database lives in a named volume.

## Stop

```sh
docker compose down
```

To discard the disposable account, route, and blank certificate volume, use `docker compose down --volumes` instead. This removes the two volumes created for this example.

## Verification and scope

I tested first-user setup and route creation through the local application API. I verified matching and unmatched hostname requests and the stored route after restarting. The browser setup steps use the same settings. This exercise uses HTTP only and makes no certificate request.

See the [network paths guide](../../docs/runbooks/network-paths.md#nginx-proxy-manager). [Upstream Docker setup](https://nginxproxymanager.com/setup/) · [NGINX Proxy Manager source](https://github.com/NginxProxyManager/nginx-proxy-manager)
