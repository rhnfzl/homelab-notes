import json
from decimal import Decimal, InvalidOperation
from pathlib import Path


def parse_amount(value):
    if not isinstance(value, str):
        raise ValueError("Use a decimal string for each amount.")
    amount = Decimal(value)
    if not amount.is_finite() or amount < 0 or amount.as_tuple().exponent != -2:
        raise ValueError("Use a nonnegative amount with two decimal places.")
    return amount


def choose_candidates(observations, policy):
    minimum_drop = parse_amount(policy["minimum_drop"])
    if minimum_drop == 0:
        raise ValueError("Set a minimum drop greater than zero.")
    for observation in observations:
        if observation["currency"] != policy["currency"]:
            raise ValueError("The observation currency must match the policy.")
        price = parse_amount(observation["current"])
        drop = parse_amount(observation["previous"]) - price
        if drop >= minimum_drop:
            yield {
                "sample": observation["sample"],
                "currency": observation["currency"],
                "price": str(price),
                "drop": str(drop),
            }


if __name__ == "__main__":
    try:
        observations = json.loads(Path("observations.json").read_text(encoding="utf-8"))
        policy = json.loads(Path("policy.json").read_text(encoding="utf-8"))
        print(json.dumps(list(choose_candidates(observations, policy)), indent=2))
    except (InvalidOperation, KeyError, TypeError, ValueError) as error:
        raise SystemExit(f"Invalid sample input: {error}") from None
