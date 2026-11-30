# Collect a system sample with Beszel

Connect an isolated agent to a Beszel hub and check that the hub receives metrics. Use the exercise to distinguish an agent that enrolled from one that is sending data.

The agent runs on an internal Docker network. It uses no host mounts, host networking, or Docker socket. It reports metrics from the Linux environment it can see. This example does not show the Docker host's container inventory.

## Start the hub

Install Docker with Compose. From this directory, run the following commands.

```sh
docker compose --profile agent config --quiet
docker compose up --detach --wait hub
```

Open <http://localhost:18090> and create a disposable account. Use `operator@lab.example.test` and a password unique to this exercise. Set `BESZEL_PORT` in your shell before starting if you need another port.

## Enroll the agent

1. In the hub, choose **Add System**.
2. Enter `Sample agent` as the name and `agent.example.test` as **Host / IP**. Leave the port at `45876`.
3. Copy the generated **Public Key** and **Token**. Save the system in the hub.
4. Run the following in a terminal. Paste each value at its prompt.

```sh
printf 'Public Key: '
IFS= read -r BESZEL_PUBLIC_KEY
printf 'Token: '
IFS= read -r BESZEL_AGENT_TOKEN
BESZEL_PUBLIC_KEY="$BESZEL_PUBLIC_KEY" BESZEL_AGENT_TOKEN="$BESZEL_AGENT_TOKEN" \
  docker compose --profile agent up --detach agent
unset BESZEL_PUBLIC_KEY BESZEL_AGENT_TOKEN
```

The agent opens a WebSocket connection to the hub inside the Compose network. SSH is disabled on both services. After the system reports that it is up, open it and look for a current metrics sample. Allow a minute for the first stored sample.

## Clean up

```sh
docker compose --profile agent down
```

The account, enrollment, and metrics use temporary storage. Start with a new key and token if you run the exercise again.

## What I checked

I created a fresh hub account and enrolled an agent through the local API. The hub marked the system up and returned a stored system metrics record. Docker confirmed that the agent had no host mounts or published ports, ran without privileged access, and dropped all Linux capabilities. [Beszel project](https://github.com/henrygd/beszel) and [Beszel setup guide](https://beszel.dev/guide/getting-started).
