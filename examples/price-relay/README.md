# Select a price alert with a sample relay

Turn synthetic price observations into alert candidates using a sample rule. The watch stage extracts a price. The relay stage decides whether its decrease meets the minimum.

## Run and check

Install Docker with the Compose plugin. Run these commands in this directory.

```sh
docker compose config --quiet
docker compose run --rm -T relay
```

[The sample policy](policy.json) selects decreases of `5.00` USD or more. The output contains two candidates. The price is `40.00` for `at threshold` and `35.00` for `large drop`. The unchanged price, smaller decrease, and increase produce no candidate.

Change `minimum_drop` to `6.00` and run the example again. Only `large drop` remains. Restore the sample policy to repeat the first check.

The container has no network, and the output stays in the terminal. The sample uses its own [observation format](observations.json) with normalized prices. It demonstrates the decision step. Use the [price watch example](../price-watch/README.md) for the extraction step. A live relay needs a separate input adapter and notification settings.

Each `run --rm` removes its container. `docker compose down` clears the project after an interrupted run.

## Replay a restored queue

Suppose a backup contains an old alert, an interrupted send and a new drop. Only the new drop should reach the test receiver. Use the same event ID on each replay. A price alone cannot identify an event because two sales can have the same price.

```sh
docker compose run --rm -T relay python - <<'PY'
import json
from pathlib import Path
from relay import choose_candidates

policy = json.loads(Path("policy.json").read_text())
samples = json.loads(Path("observations.json").read_text())
offers = {item["sample"]: item for item in choose_candidates(samples, policy)}
queue = {"sale-1": "at threshold", "sale-2": "large drop", "sale-3": "large drop"}
receipts = {"sale-1": "confirmed", "sale-2": "unknown", "sale-3": "unsent"}
received = []
for _ in range(2):
    for event, sample in queue.items():
        if receipts.get(event) == "unsent":
            received.append((event, offers[sample]["price"]))
            receipts[event] = "confirmed"
assert received == [("sale-3", "35.00")]
assert receipts["sale-2"] == "unknown"
print(received)
PY
```

Expect `[('sale-3', '35.00')]`. The two passes share the same in-memory receipts. The example sends nothing and discards its state on exit. A real relay needs durable receipts and a way to [reconcile interrupted sends](../../docs/runbooks/personal-apps.md#recover-price-alerts-without-sending-repeats).

I tested both thresholds and checked that a mismatched currency fails before returning any candidates.

[Python container image](https://hub.docker.com/_/python)
