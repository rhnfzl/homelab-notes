# Decode a synthetic eBUS message with ebusd

Check one ebusd message definition and decode a fabricated reading. ebusd injects the frame as received data and reads the result from its cache.

## Run and check

Install Docker with the Compose plugin. Run these commands in this directory.

```sh
docker compose config --quiet
docker compose run --rm -T ebusd --configpath=/fixture --checkconfig
docker compose run --rm -T ebusd
```

The configuration check reports one message. The run reports `received read demo temperature` and returns `42` from `read -m 3600 -c demo temperature`. Change the last frame byte from `2A` to `2B` to try a value of `43`.

The demo points ebusd at the container's `/dev/null` and enables read-only mode. ebusd reports that the serial transport is unavailable. The injected frame still decodes in memory. Compose attaches no hardware or network. The example covers message definitions and cached reads. Adapter connections, polling, and MQTT forwarding need a separate test.

Each `run --rm` removes its container after the command exits. Run `docker compose down` to clear the Compose project if a run stops early.

I checked the message definition and verified both synthetic results, `42` and `43`.

[ebusd run options](https://github.com/john30/ebusd/wiki/2.-Run) · [Message definitions](https://github.com/john30/ebusd/wiki/4.1.-Message-definition) · [ebusd 26.1](https://github.com/john30/ebusd/releases/tag/26.1)
