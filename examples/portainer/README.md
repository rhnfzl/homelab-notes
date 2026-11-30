# Start a Portainer CE management interface

Start Portainer's HTTPS interface and create a disposable administrator before connecting any engine. Use this example to set up access to the management interface independently of the systems it can control.

## Start the interface

Use Docker with Compose and a web browser. Run from this directory:

```sh
docker compose config --quiet
docker compose up --detach
```

Open <https://127.0.0.1:19443>. This local exercise uses Portainer's self-signed certificate. Set `PORTAINER_PORT` before startup to use another loopback port. Read the setup token from `docker compose logs portainer` when the first-run screen asks for it. Use it only in the local browser session. Create a disposable administrator account.

Check that the environments list is empty. The example publishes no agent port and mounts no Docker socket. It stores account settings in `portainer-data`.

## Connect an optional disposable engine

If you have a separate test Docker host, follow Portainer's Docker Standalone API setup with TLS and certificate verification. In Portainer, add its Docker API endpoint as an environment. Use credentials and certificates created only for that host. Check that Portainer lists the test engine's containers. Keep the management UI and API off public interfaces.

## Clean up

```sh
docker compose down
```

Use `docker compose down --volumes` to remove this exercise's state. Remove the disposable endpoint and credentials when you finish any separate engine exercise.

I initialized the local account with a setup token. I signed in, confirmed that the environments list was empty, and signed in again after replacing the container. The optional connection to a test engine needs a separate check.

See [Portainer CE installation](https://docs.portainer.io/start/install-ce/server/docker/linux), [setup token](https://docs.portainer.io/faqs/installing/setup-token), and [Docker API environment setup](https://docs.portainer.io/admin/environments/add/docker/api).
