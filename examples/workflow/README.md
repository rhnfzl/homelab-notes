# Classify a sample reading

Run one n8n workflow with a synthetic power reading. The workflow creates a 450 W reading, compares it with a 400 W threshold, and records the result.

## Run

Install Docker with the Compose plugin. Run these commands from this directory.

```sh
docker compose config --quiet
docker compose run --rm -T workflow
```

The final node, `Classify reading`, reports `watts: 450` and `aboveThreshold: true`. Edit the `Sample reading` value in [reading.json](reading.json) to try a value below the threshold.

Docker may download the n8n image before it starts. The workflow container has no network, publishes no ports, and uses temporary storage. The sample uses no accounts, credentials, or external webhooks.

## Stop and clean up

If the run is still active, press Ctrl+C. The `--rm` option tells Docker to remove the container after it stops. Run `docker compose down` to clean up the Compose project.

## What I checked

I ran the CLI workflow at 450 W and 350 W. It returned `true` and `false` respectively. Both runs used a container with networking disabled, and the containers exited and were removed.

[Upstream n8n project](https://github.com/n8n-io/n8n)
