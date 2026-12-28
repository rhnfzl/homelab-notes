"""Pick a digest from chronological observations of one mutable image tag."""

from datetime import datetime, timedelta, timezone
import re

AGE = timedelta(days=14)
TENURE = timedelta(days=7)


def eligible_digest(observations, now):
    if now.utcoffset() is None:
        raise ValueError("Use timezone-aware timestamps")
    now = now.astimezone(timezone.utc)

    history = []
    previous = None
    for seen, digest in observations:
        if seen.utcoffset() is None:
            raise ValueError("Use timezone-aware timestamps")
        seen = seen.astimezone(timezone.utc)
        if seen > now or (previous is not None and seen <= previous):
            raise ValueError("Observations must be chronological and no later than now")
        if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
            raise ValueError("Expected an immutable SHA-256 image digest")
        previous = seen

        known = [entry[0] for entry in history]
        if digest in known:
            # A return to a known digest withdraws the entries after it.
            index = known.index(digest)
            history = history[: index + 1]
        else:
            if history:
                _, first_seen = history[-1]
                if seen - first_seen < TENURE:
                    history.pop()
            history.append((digest, seen))

    for digest, first_seen in reversed(history):
        if now - first_seen >= AGE:
            return digest
    return None


def eligible_updates(histories, lookups, now):
    """Return eligible images for this poll. A missing lookup leaves its log intact."""
    updates = {}
    for tag, observations in histories.items():
        if tag not in lookups:
            continue
        current = [*observations, (now, lookups[tag])]
        digest = eligible_digest(current, now)
        if digest is not None:
            updates[tag] = digest
    return updates


if __name__ == "__main__":
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    older = "sha256:" + "a" * 64
    newer = "sha256:" + "b" * 64
    observations = [(start, older), (start + timedelta(days=8), newer)]
    print(eligible_digest(observations, start + timedelta(days=15)) or "waiting")
