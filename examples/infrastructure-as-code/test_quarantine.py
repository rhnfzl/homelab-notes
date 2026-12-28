from datetime import datetime, timedelta, timezone
import unittest
from zoneinfo import ZoneInfo

from quarantine import eligible_digest, eligible_updates

A, B, C = ("sha256:" + character * 64 for character in "abc")
START = datetime(2025, 1, 1, tzinfo=timezone.utc)


def day(offset):
    return START + timedelta(days=offset)


class QuarantineTest(unittest.TestCase):
    def test_failed_lookup_skips_only_that_tag_and_keeps_its_age(self):
        histories = {"reader": [(day(0), A)], "cache": [(day(0), B)]}
        self.assertEqual(
            eligible_updates(histories, {"reader": A}, day(15)), {"reader": A}
        )
        self.assertEqual(histories["cache"], [(day(0), B)])
        self.assertEqual(
            eligible_updates(histories, {"reader": A, "cache": B}, day(16)),
            {"reader": A, "cache": B},
        )

    def test_current_lookup_can_withdraw_a_candidate_before_merge(self):
        histories = {"reader": [(day(0), A), (day(8), B)]}
        self.assertEqual(
            eligible_updates(histories, {"reader": A}, day(23)), {"reader": A}
        )
        self.assertEqual(eligible_updates(histories, {}, day(23)), {})

    def test_waits_for_full_age(self):
        log = [(day(0), A), (day(5), A)]
        self.assertIsNone(eligible_digest(log, day(13)))
        self.assertEqual(eligible_digest(log, day(14)), A)

    def test_later_tag_does_not_starve_eligible_digest(self):
        log = [(day(0), A), (day(7), B)]
        self.assertEqual(eligible_digest(log, day(14)), A)
        self.assertEqual(eligible_digest(log, day(21)), B)

    def test_short_tenure_resets_when_digest_returns(self):
        log = [(day(0), A), (day(6), B), (day(8), A)]
        self.assertIsNone(eligible_digest(log, day(14)))
        self.assertEqual(eligible_digest(log, day(22)), A)

    def test_revert_withdraws_replaced_candidate(self):
        log = [(day(0), A), (day(7), B), (day(14), C), (day(16), A)]
        self.assertEqual(eligible_digest(log, day(50)), A)

    def test_waits_for_elapsed_time_across_clock_change(self):
        local = ZoneInfo("Europe/Paris")
        observations = [(datetime(2025, 3, 22, 12, tzinfo=local), A)]
        self.assertIsNone(
            eligible_digest(observations, datetime(2025, 4, 5, 12, tzinfo=local))
        )
        self.assertEqual(
            eligible_digest(observations, datetime(2025, 4, 5, 13, tzinfo=local)), A
        )

    def test_rejects_bad_input(self):
        for log in (
            [(day(0), "latest")],
            [(day(3), A), (day(2), B)],
            [(day(5), A), (day(5), B)],
            [(day(10), A)],
            [(datetime(2025, 1, 1), A)],
        ):
            with self.subTest(log=log), self.assertRaises(ValueError):
                eligible_digest(log, day(9))
