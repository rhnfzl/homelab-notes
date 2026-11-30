# Transform an MQTT event before forwarding it

This standalone bridge shows how a separate account can read one topic, select a field, and publish a smaller message. It uses the [broker exercise](README.md) and synthetic data. Connect the [Home Assistant sensor](home-assistant.md) separately if you want the consumer view.

Use a new Compose project and a Bash terminal. Run these commands from this directory. Enter three disposable passwords when prompted.

```sh
export COMPOSE_PROJECT_NAME=homelab-transform-example
export COMPOSE_FILE=compose.yaml:transform.compose.yaml
docker compose run --rm --user root --entrypoint sh broker -c '
  mosquitto_passwd -c /mosquitto/auth/users publisher &&
  mosquitto_passwd /mosquitto/auth/users reader &&
  mosquitto_passwd /mosquitto/auth/users bridge &&
  chown mosquitto:mosquitto /mosquitto/auth /mosquitto/auth/users &&
  chmod 700 /mosquitto/auth
'
printf 'Bridge password: '
read -rs BRIDGE_PASSWORD
printf '\n'
export BRIDGE_PASSWORD
docker compose config --quiet
docker compose up -d --build
unset BRIDGE_PASSWORD
```

Wait for the services to start. In the first terminal, run the broker exercise's [reader command](README.md#check-delivery-and-access). Use the same project and Compose files in a second terminal and publish a fixture.

```sh
export COMPOSE_PROJECT_NAME=homelab-transform-example
export COMPOSE_FILE=compose.yaml:transform.compose.yaml
printf 'Publisher password: '
read -rs publisher_password
printf '\n'
docker compose exec -T broker mosquitto_pub -u publisher -P "$publisher_password" \
  -t example/health/raw -q 1 -m '{"reading":42,"internal":"synthetic-only"}'
unset publisher_password
```

The reader should receive `{"kind": "fixture", "value": 42}`. The bridge only forwards an integer between 0 and 100. Try a string in a separate run. The reader should time out. The bridge sends no result for invalid input.

Stop the exercise and remove the disposable account hashes with `docker compose down --volumes` while both Compose files are selected.

The publisher can write only to the raw topic. The bridge account publishes the transformed event. I tested valid delivery, rejection of invalid input, and refusal when the raw publisher tried to bypass the bridge.
