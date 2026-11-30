# Save and search a bookmark with Karakeep

Save a synthetic text bookmark and find it again. Karakeep keeps the bookmark. Meilisearch indexes it, and Chrome fetches pages when you save a link.

## Run

Install Docker with the Compose plugin, a browser, `curl`, and `openssl`. Run these commands from this directory.

```sh
umask 077
cp .env.example .env
openssl rand -hex 32
openssl rand -hex 32
```

Set `NEXTAUTH_SECRET` and `MEILI_MASTER_KEY` in `.env` to the two distinct generated values. Keep `.env` private.

```sh
docker compose config --quiet
docker compose up --detach --wait
curl --fail --silent --show-error http://127.0.0.1:13001/api/health
```

Open <http://127.0.0.1:13001/>. Create an account with a sample name, `reader@example.test`, and a local password. Enter `violet notebook` in **New bookmark** and select **Save**. Open **Search**, enter `violet`, and confirm the bookmark appears.

## Stop and check persistence

```sh
docker compose down
docker compose up --detach --wait
```

Sign in again and find the bookmark. Stop the lab with `docker compose down`. The `bookmarks` and `indexes` volumes retain their data. `docker compose down --volumes` deletes both volumes and the account, bookmarks, and search index they contain.

Karakeep listens on your machine. The browser and search service have no published ports. The exercise uses no external model provider or browser extension.

I tested signup, saving and searching for the sample bookmark, and signing in to find it after replacing the containers. I checked that Karakeep can reach the browser and search services. This exercise does not test fetching a web page.

[Karakeep Docker installation](https://docs.karakeep.app/installation/docker/) · [Karakeep image releases](https://github.com/karakeep-app/karakeep/releases)
