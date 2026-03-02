import io
import json
import os
import tempfile
import unittest

from ubounty.cli import main
from ubounty.wallet import get_config_path, is_valid_wallet_address


VALID_ADDRESS = "0x1234567890abcdef1234567890abcdef12345678"
OTHER_ADDRESS = "0xabcdefabcdefabcdefabcdefabcdefabcdefabcd"


def run_cli(args: list[str], stdin_text: str = "") -> tuple[int, str, str]:
    stdout = io.StringIO()
    stderr = io.StringIO()
    stdin = io.StringIO(stdin_text)
    exit_code = main(args, stdin=stdin, stdout=stdout, stderr=stderr)
    return exit_code, stdout.getvalue(), stderr.getvalue()


def read_config() -> dict:
    with get_config_path().open("r", encoding="utf-8") as handle:
        return json.load(handle)


class WalletCliTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.original_home = os.environ.get("HOME")
        os.environ["HOME"] = self.tempdir.name

    def tearDown(self) -> None:
        if self.original_home is None:
            os.environ.pop("HOME", None)
        else:
            os.environ["HOME"] = self.original_home
        self.tempdir.cleanup()

    def test_connect_uses_option_and_persists_wallet(self) -> None:
        exit_code, stdout, stderr = run_cli(["wallet", "connect", "--address", VALID_ADDRESS])

        self.assertEqual(exit_code, 0)
        self.assertEqual(stderr, "")
        self.assertIn(f"Connected wallet: {VALID_ADDRESS}", stdout)
        self.assertEqual(read_config(), {"wallet_address": VALID_ADDRESS})

    def test_connect_prompts_for_wallet_address(self) -> None:
        exit_code, stdout, stderr = run_cli(["wallet", "connect"], stdin_text=f"{VALID_ADDRESS}\n")

        self.assertEqual(exit_code, 0)
        self.assertEqual(stderr, "")
        self.assertIn("Enter wallet address:", stdout)
        self.assertEqual(read_config()["wallet_address"], VALID_ADDRESS)

    def test_connect_rejects_invalid_wallet_address(self) -> None:
        exit_code, stdout, stderr = run_cli(["wallet", "connect", "--address", "not-an-address"])

        self.assertEqual(exit_code, 1)
        self.assertEqual(stdout, "")
        self.assertIn("0x followed by 40 hexadecimal characters", stderr)
        self.assertFalse(get_config_path().exists())

    def test_connect_requires_confirmation_before_overwrite(self) -> None:
        run_cli(["wallet", "connect", "--address", VALID_ADDRESS])

        exit_code, stdout, stderr = run_cli(
            ["wallet", "connect", "--address", OTHER_ADDRESS],
            stdin_text="n\n",
        )

        self.assertEqual(exit_code, 1)
        self.assertEqual(stderr, "")
        self.assertIn(f"Warning: wallet already connected: {VALID_ADDRESS}", stdout)
        self.assertIn("Wallet connection unchanged.", stdout)
        self.assertEqual(read_config()["wallet_address"], VALID_ADDRESS)

    def test_connect_overwrites_after_confirmation(self) -> None:
        run_cli(["wallet", "connect", "--address", VALID_ADDRESS])

        exit_code, stdout, stderr = run_cli(
            ["wallet", "connect", "--address", OTHER_ADDRESS],
            stdin_text="y\n",
        )

        self.assertEqual(exit_code, 0)
        self.assertEqual(stderr, "")
        self.assertIn(f"Connected wallet: {OTHER_ADDRESS}", stdout)
        self.assertEqual(read_config()["wallet_address"], OTHER_ADDRESS)

    def test_show_displays_connected_wallet(self) -> None:
        run_cli(["wallet", "connect", "--address", VALID_ADDRESS])

        exit_code, stdout, stderr = run_cli(["wallet", "show"])

        self.assertEqual(exit_code, 0)
        self.assertEqual(stderr, "")
        self.assertEqual(stdout.strip(), f"Connected wallet: {VALID_ADDRESS}")

    def test_show_returns_non_zero_when_wallet_missing(self) -> None:
        exit_code, stdout, stderr = run_cli(["wallet", "show"])

        self.assertEqual(exit_code, 1)
        self.assertEqual(stdout, "")
        self.assertIn("No wallet connected.", stderr)

    def test_disconnect_removes_wallet_after_confirmation(self) -> None:
        run_cli(["wallet", "connect", "--address", VALID_ADDRESS])

        exit_code, stdout, stderr = run_cli(["wallet", "disconnect"], stdin_text="yes\n")

        self.assertEqual(exit_code, 0)
        self.assertEqual(stderr, "")
        self.assertIn("Wallet disconnected.", stdout)
        self.assertEqual(read_config(), {})

    def test_disconnect_preserves_other_config_fields(self) -> None:
        config_path = get_config_path()
        config_path.parent.mkdir(parents=True, exist_ok=True)
        with config_path.open("w", encoding="utf-8") as handle:
            json.dump({"wallet_address": VALID_ADDRESS, "network": "base"}, handle)

        exit_code, stdout, stderr = run_cli(["wallet", "disconnect"], stdin_text="y\n")

        self.assertEqual(exit_code, 0)
        self.assertEqual(stderr, "")
        self.assertIn("Wallet disconnected.", stdout)
        self.assertEqual(read_config(), {"network": "base"})

    def test_disconnect_requires_confirmation(self) -> None:
        run_cli(["wallet", "connect", "--address", VALID_ADDRESS])

        exit_code, stdout, stderr = run_cli(["wallet", "disconnect"], stdin_text="n\n")

        self.assertEqual(exit_code, 1)
        self.assertEqual(stderr, "")
        self.assertIn("Wallet connection unchanged.", stdout)
        self.assertEqual(read_config()["wallet_address"], VALID_ADDRESS)

    def test_disconnect_returns_non_zero_when_wallet_missing(self) -> None:
        exit_code, stdout, stderr = run_cli(["wallet", "disconnect"], stdin_text="yes\n")

        self.assertEqual(exit_code, 1)
        self.assertEqual(stdout, "")
        self.assertIn("No wallet connected.", stderr)

    def test_wallet_address_validation(self) -> None:
        self.assertTrue(is_valid_wallet_address(VALID_ADDRESS))
        self.assertFalse(is_valid_wallet_address("1234567890abcdef1234567890abcdef12345678"))
        self.assertFalse(is_valid_wallet_address("0x123"))
        self.assertFalse(is_valid_wallet_address("0xZZ34567890abcdef1234567890abcdef12345678"))


if __name__ == "__main__":
    unittest.main()
