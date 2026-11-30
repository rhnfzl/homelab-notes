# Generate and cache a sample feed with RSSHub

Request a feed from an RSSHub test route and see what RSSHub writes to Redis. This example uses the test route bundled with RSSHub and generates a feed without fetching a source page.

## Run and check

Install Docker with the Compose plugin. Run these commands in this directory.

```sh
docker compose config --quiet
docker compose up --detach --wait
docker compose exec -T rsshub curl -fSs http://127.0.0.1:1200/test/cache
docker compose exec -T cache redis-cli --raw GET test:test
docker compose exec -T cache redis-cli TTL test:test
```

The feed includes a test item with `Cache1` in its description. The Redis value contains the same text. The positive TTL, or time to live, shows how many seconds remain before the key expires. Request the feed again to see the cached response.

The services share an internal Docker network, and Compose publishes no ports. The cache lives in memory. Real feeds can require an outbound connection, browser automation, or source-specific credentials. This example uses the local route only.

## Stop

```sh
docker compose down
```

I tested both health checks, identical feed responses on two requests, the cached Redis value, and its positive TTL.

[RSSHub deployment guide](https://docs.rsshub.app/deploy/) · [RSSHub's built-in test route](https://github.com/DIYgod/RSSHub/blob/v2026.11.30-8798.ge5108a1/lib/routes/test/index.ts#L102-L115) · [Redis Docker image](https://hub.docker.com/_/redis)
