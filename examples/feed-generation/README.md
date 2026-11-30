# Turn sample notices into an RSS feed

Serve two sample notices as RSS and see which requests use the cache. The feed generator reads a local JSON fixture. It makes no requests to other services.

This example shows the feed generation and caching pattern with Python's standard library. In a larger setup, [RSSHub](https://github.com/DIYgod/RSSHub) provides ready-made integrations.

## Run

Install Docker with the Compose plugin and have `curl` available. Run these commands from this directory.

```sh
docker compose config --quiet
docker compose up -d --wait
curl -fsS -D - http://127.0.0.1:8084/feed.xml
curl -fsS -D - http://127.0.0.1:8084/feed.xml
```

Look for `X-Feed-Cache: miss` on the first request and `X-Feed-Cache: hit` on the second. Both responses should contain the same RSS items. The single-entry cache stores the rendered XML and replaces it when the fixture changes. It starts empty after a restart.

The example publishes a loopback-only port. If port 8084 is busy, set `FEED_PORT` to a free local port and use that port in the URLs. The links inside the feed use the reserved `example.test` domain.

If Python 3 is available on your machine, run `python3 -m unittest -q` to check XML rendering and cache replacement.

## Clean up

```sh
docker compose down
```

The container stores no application data. The fixture stays in this directory.

## What I checked

I ran the container, requested the feed twice, and checked for a cache miss followed by a hit. Both responses contained the same two items. I verified teardown and ran the unit test for XML rendering and cache replacement.
