import json
import os

from paho.mqtt.client import CallbackAPIVersion, Client


def subscribe(client, _userdata, _flags, reason_code, _properties):
    if reason_code.is_failure:
        raise RuntimeError("The broker rejected the bridge connection")
    client.subscribe("example/health/raw", qos=1)


def transform(client, _userdata, message):
    try:
        value = json.loads(message.payload)["reading"]
    except (UnicodeDecodeError, ValueError, KeyError, TypeError):
        return
    if type(value) is not int or not 0 <= value <= 100:
        return
    client.publish(
        "example/health/event", json.dumps({"kind": "fixture", "value": value}), qos=1
    )


def main():
    password = os.environ.get("BRIDGE_PASSWORD")
    if not password:
        raise SystemExit(
            "Set BRIDGE_PASSWORD to the disposable bridge account password"
        )
    client = Client(CallbackAPIVersion.VERSION2)
    client.username_pw_set("bridge", password)
    client.on_connect = subscribe
    client.on_message = transform
    client.connect_async("broker", 1883)
    client.loop_forever(retry_first_connection=True)


if __name__ == "__main__":
    main()
