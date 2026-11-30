# MQTT bridge and Mosquitto

Send a synthetic event through Mosquitto and read it back with a separate account. This models the broker side of the [health data path](../../docs/runbooks/health-data.md).

The broker runs on an internal Docker network without a host port. Use Docker with Compose and a Bash terminal. Work from `examples/mqtt-bridge`.

## Start the broker

Choose two disposable passwords. Enter them when `mosquitto_passwd` prompts. The commands store hashes in the local `auth` volume.

```sh
docker compose config --quiet
docker compose run --rm --user root --entrypoint sh broker -c '
  mosquitto_passwd -c /mosquitto/auth/users publisher &&
  mosquitto_passwd /mosquitto/auth/users reader &&
  chown mosquitto:mosquitto /mosquitto/auth /mosquitto/auth/users &&
  chmod 700 /mosquitto/auth
'
docker compose up -d
```

## Check delivery and access

Attempt a publish without credentials. Expect a connection refusal.

```sh
docker compose exec -T broker mosquitto_pub -t example/health/event -m '{}'
```

Open two terminals in this directory. Read the passwords into local shell variables. Use the first terminal to subscribe. The client waits for one event and times out after 30 seconds.

```sh
printf 'Reader password: '
read -rs reader_password
printf '\n'
docker compose exec -T broker mosquitto_sub -u reader -P "$reader_password" \
  -t example/health/event -q 1 -C 1 -W 30
unset reader_password
```

Publish from the second terminal while the subscriber is waiting.

```sh
printf 'Publisher password: '
read -rs publisher_password
printf '\n'
docker compose exec -T broker mosquitto_pub -u publisher -P "$publisher_password" \
  -t example/health/event -q 1 -m '{"kind":"fixture","value":7}'
unset publisher_password
```

The first terminal prints `{"kind":"fixture","value":7}`. The publisher can write to that topic. The reader has read access. These are disposable passwords because the client passes them on the command line.

## Remove the exercise

```sh
docker compose down --volumes
```

This deletes this exercise's password hashes. I checked that the broker refused an anonymous connection, delivered the synthetic event, and left no container or volume after teardown. See the [Mosquitto documentation](https://mosquitto.org/documentation/) for broker configuration and client options.
