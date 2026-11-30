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

I tested both thresholds and checked that a mismatched currency fails before returning any candidates.

[Python container image](https://hub.docker.com/_/python)
