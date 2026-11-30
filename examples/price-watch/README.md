# Watch a price with changedetection.io

Watch a price on a synthetic shop page. The watch looks at the price element, so editing the page heading should leave its history unchanged. This exercise models the watch side of my [price alert flow](../../docs/runbooks/personal-apps.md#price-watch-with-changedetectionio).

## Run the watcher

Install Docker with Compose. From this directory, run the following commands.

```sh
docker compose config --quiet
docker compose up --detach --wait
```

Open <http://localhost:15000>. If you need another port, set `PRICE_WATCH_PORT` in your shell before starting. The dashboard starts with one watch named **Sample mug**. The CSS selector `#price` limits the watch to the price element. Wait for the first check, then open **Preview** and look for `42.00`.

The fixture and watcher share an internal Docker network. The watcher allows private addresses to fetch the fixture. A reverse proxy exposes the dashboard on loopback. Leave these settings scoped to this disposable exercise.

## Change the heading, then the price

Update only the fixture heading.

```sh
FIXTURE_TITLE='Updated shop heading' docker compose up --detach --no-deps shop
```

Click **Recheck** for the watch. Wait until its last check advances. The preview still shows `42.00`, and the watch has no new snapshot.

Change the price and recheck the watch again.

```sh
FIXTURE_TITLE='Updated shop heading' FIXTURE_PRICE=35.00 \
  docker compose up --detach --no-deps shop
```

Open **Diff** after the check finishes. The latest change should show `42.00` replaced by `35.00`. The exercise uses fictional prices.

## Clean up

```sh
docker compose down
```

The temporary datastore disappears when the watcher stops.

## What I checked

I ran the pinned containers, rechecked the watch through its local API, and read back the snapshots. The heading change left one snapshot. The price change added a second snapshot with `35.00`. This example mutes notifications and leaves out the price relay and browser automation. [changedetection.io project](https://github.com/dgtlmoon/changedetection.io) and [watch API](https://github.com/dgtlmoon/changedetection.io/blob/0.70.4/docs/api-spec.yaml).
