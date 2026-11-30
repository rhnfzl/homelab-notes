# See an MQTT event in Home Assistant

Receive a synthetic reading and verify that it reaches an entity in Home Assistant. My lab runs Home Assistant OS. This exercise uses Home Assistant Container, a disposable broker, and no physical devices.

Run the [broker setup](README.md#start-the-broker) first and keep both disposable passwords. Then start the Home Assistant service from the same directory.

```sh
docker compose -f compose.yaml -f home-assistant.compose.yaml config --quiet
docker compose -f compose.yaml -f home-assistant.compose.yaml up -d
```

Open <http://localhost:18123> and finish onboarding with a disposable account. Go to **Settings > Devices & services > Add integration** and select **MQTT**.

- Broker: `broker`
- Port: `1883`
- Username: `reader`
- Password: the reader password you chose for the broker.

Leave the other MQTT settings at their defaults. Publish a retained fixture message so the sensor can read it when its subscription starts. Use the disposable publisher password from the broker setup.

```sh
printf 'Publisher password: '
read -rs publisher_password
printf '\n'
docker compose -f compose.yaml -f home-assistant.compose.yaml exec -T broker \
  mosquitto_pub -u publisher -P "$publisher_password" -t example/health/event \
  -q 1 -r -m '{"kind":"fixture","value":7}'
unset publisher_password
```

In **Developer tools > States**, find `sensor.fixture_event` and check that its state is `7`. Repeat with `11` and check that the state changes. This check verifies that the event reaches the entity.

Remove the two services and the disposable accounts and settings when finished.

```sh
docker compose -f compose.yaml -f home-assistant.compose.yaml down --volumes
```

I set up the disposable account and MQTT integration through the local API. The sensor reported both synthetic values, and teardown removed the services and volumes. The exercise covers the broker and entity. It uses no device integrations or live automation.

See the official [MQTT integration](https://www.home-assistant.io/integrations/mqtt/) and [MQTT sensor](https://www.home-assistant.io/integrations/sensor.mqtt/) guides.
