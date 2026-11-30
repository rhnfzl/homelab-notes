import contextlib
import io
import json
import subprocess
import unittest
from unittest.mock import patch

import create_fixture


ARGS = [
    "--id",
    "9000",
    "--storage",
    "example-scratch",
    "--template",
    "example-templates:vztmpl/example-linux.tar.zst",
]


def reply(data):
    return subprocess.CompletedProcess([], 0, stdout=json.dumps(data))


class FixtureTests(unittest.TestCase):
    def setUp(self):
        self.runner = self.enterContext(patch("create_fixture.subprocess.run"))
        self.enterContext(patch("create_fixture.os.geteuid", return_value=0))
        self.enterContext(
            patch("create_fixture.socket.gethostname", return_value="example-node")
        )
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.enterContext(contextlib.redirect_stderr(io.StringIO()))
        self.storage = {
            "storage": "example-scratch",
            "active": 1,
            "shared": 0,
            "avail": 8 * 1024**3,
        }
        self.templates = [{"volid": ARGS[-1]}]

    def test_preview_makes_read_only_calls(self):
        self.runner.side_effect = [
            reply([self.storage]),
            reply(self.templates),
            reply(9000),
        ]

        self.assertEqual(create_fixture.main(ARGS), 0)
        calls = [call.args[0] for call in self.runner.call_args_list]
        self.assertEqual(len(calls), 3)
        self.assertTrue(all(command[:2] == ["pvesh", "get"] for command in calls))
        self.assertEqual(calls[-1][2:5], ["/cluster/nextid", "--vmid", "9000"])

    def test_explicit_apply_uses_bounded_container_options(self):
        self.runner.side_effect = [
            reply([self.storage]),
            reply(self.templates),
            reply(9000),
            reply(None),
        ]

        self.assertEqual(create_fixture.main([*ARGS, "--apply"]), 0)
        self.assertEqual(
            self.runner.call_args.args[0],
            [
                "pct",
                "create",
                "9000",
                ARGS[-1],
                "--rootfs",
                "example-scratch:4",
                "--hostname",
                "proxmox-fixture",
                "--tags",
                "homelab-fixture",
                "--cores",
                "1",
                "--memory",
                "512",
                "--swap",
                "0",
                "--unprivileged",
                "1",
                "--onboot",
                "0",
                "--start",
                "0",
                "--force",
                "0",
            ],
        )

    def test_shared_inactive_or_small_storage_blocks_apply(self):
        for changes in ({"shared": 1}, {"active": 0}, {"avail": 1}):
            with self.subTest(changes=changes):
                self.runner.reset_mock()
                self.runner.side_effect = [reply([{**self.storage, **changes}])]
                self.assertEqual(create_fixture.main([*ARGS, "--apply"]), 1)
                self.assertEqual(self.runner.call_count, 1)

    def test_missing_template_blocks_apply(self):
        self.runner.side_effect = [reply([self.storage]), reply([])]

        self.assertEqual(create_fixture.main([*ARGS, "--apply"]), 1)
        self.assertEqual(self.runner.call_count, 2)

    def test_unavailable_id_blocks_apply(self):
        occupied = subprocess.CalledProcessError(1, ["pvesh", "get", "/cluster/nextid"])
        self.runner.side_effect = [
            reply([self.storage]),
            reply(self.templates),
            occupied,
        ]

        self.assertEqual(create_fixture.main([*ARGS, "--apply"]), 1)
        self.assertEqual(self.runner.call_count, 3)

    def test_invalid_archive_identifier_is_rejected_before_preflight(self):
        with self.assertRaises(SystemExit):
            create_fixture.main(
                [*ARGS[:-1], "example-templates:vztmpl/../fixture.tar.zst", "--apply"]
            )

        self.runner.assert_not_called()


if __name__ == "__main__":
    unittest.main()
