# FreshRSS

Run a feed reader on your own machine. This example uses the official FreshRSS image and stores SQLite data in a Docker volume.

## Run it

Install Docker Engine with the Compose plugin, or Docker Desktop. Use a free local port and allow Docker to download the image. Run these commands from this directory.

```sh
cp .env.example .env
docker compose config --quiet
docker compose up --detach --wait
docker compose ps
```

Open <http://localhost:8080>. Choose SQLite during setup and create a local account. Keep your password outside Git. The example binds the port to loopback. Change `FRESHRSS_PORT` in `.env` if another program uses port 8080.

The health check confirms that the web server responds. Open the reader and add a feed to check your account and its ability to fetch content. Use the UI to refresh feeds.

## What I checked

I tested startup, the health check, a feed refresh, and teardown with a disposable account. I restored the SQLite data into a fresh volume, signed in, and verified that the saved category and an article survived. I did not test the browser installer.

## Stop it

```sh
docker compose down
```

The volume stays available when you start the project again. To reset a disposable installation, `docker compose down --volumes` deletes the example database and account. Take a backup first if you need the data.

See [the restore walkthrough](../../docs/backups.md) and the [FreshRSS Docker documentation](https://github.com/FreshRSS/FreshRSS/blob/1.31.0/Docker/README.md). The image has its own [FreshRSS license](https://github.com/FreshRSS/FreshRSS/blob/1.31.0/LICENSE).
