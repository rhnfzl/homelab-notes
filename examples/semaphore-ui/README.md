# Keep a Semaphore UI project across a restart

Start a local Semaphore UI instance with SQLite and create a disposable project. Check that replacing the container preserves its project and administrator account.

## Start the application

Use Docker with Compose and OpenSSL. Run from this directory. The command writes a private `.env` file and protects any file already there.

```sh
(
  umask 077
  set -C
  {
    printf 'SEMAPHORE_DEMO_PASSWORD=%s\n' "$(openssl rand -hex 24)"
    printf 'SEMAPHORE_DEMO_KEY=%s\n' "$(openssl rand -base64 32)"
  } > .env
)
docker compose config --quiet
docker compose up --detach --wait
```

Open <http://127.0.0.1:15300>. Sign in as `fixture-admin` using `SEMAPHORE_DEMO_PASSWORD` from `.env`. Create a project named `Local rehearsal`. Set `SEMAPHORE_PORT` in `.env` if you need another loopback port.

## Replace the container

```sh
docker compose up --detach --wait --force-recreate
```

Sign in again and open `Local rehearsal`. The `semaphore-data` volume keeps the SQLite database. Keep the encryption key with the recovery material if you store job credentials. Add a repository and test inventory only when you have a disposable target for the job.

## Clean up

```sh
docker compose down
```

Use `docker compose down --volumes` if you want to delete the project and local account. Keep the `.env` file private and remove it after deleting the disposable data.

I signed in through the local API, created a project, and found it after replacing the container. This exercise covers setup and project state. It uses no live inventory or job credentials. [Semaphore UI installation](https://semaphoreui.com/docs/getting-started).
