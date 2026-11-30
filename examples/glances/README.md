# Check current resource use with Glances

Read CPU and memory counters from Glances without giving it access to the Docker daemon. This local exercise shows the same kind of current measurements I use to investigate a slow service.

## Start and inspect

Use Docker with Compose and a terminal with `curl`. Run from this directory:

```sh
docker compose config --quiet
docker compose up --detach --wait
curl -fsS http://127.0.0.1:16120/api/4/cpu
curl -fsS http://127.0.0.1:16120/api/4/mem
```

Both requests return JSON with a `total` field. CPU total is a percentage. Memory total is measured in bytes. Open <http://127.0.0.1:16120> for the web view. Set `GLANCES_PORT` before startup to change the port.

The default process namespace limits the processes Glances sees. Kernel counters can still reflect its Docker Linux environment. A host installation or an agent on a guest can observe that machine directly. This example uses loopback, drops container capabilities, and uses no Docker socket or host mounts.

## Clean up

```sh
docker compose down
```

The example creates no persistent data. I checked Compose startup and read the CPU and memory API responses. I confirmed Docker left the agent in its own process namespace and removed the stack at teardown. [Glances 4.5.9 Docker guide](https://github.com/nicolargo/glances/blob/v4.5.9/docs/docker.rst).
