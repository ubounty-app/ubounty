from __future__ import annotations

import argparse
from typing import TextIO

from ubounty.wallet import (
    WALLET_KEY,
    get_stored_wallet,
    is_valid_wallet_address,
    load_config,
    save_config,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ubounty")
    subparsers = parser.add_subparsers(dest="command")

    wallet_parser = subparsers.add_parser("wallet", help="Manage wallet connection.")
    wallet_subparsers = wallet_parser.add_subparsers(dest="wallet_command")

    connect_parser = wallet_subparsers.add_parser("connect", help="Connect a wallet.")
    connect_parser.add_argument(
        "--address",
        help="Base-compatible EVM wallet address.",
    )

    wallet_subparsers.add_parser("show", help="Show the connected wallet.")
    wallet_subparsers.add_parser("disconnect", help="Disconnect the wallet.")

    return parser


def prompt(message: str, stdin: TextIO, stdout: TextIO) -> str:
    stdout.write(message)
    stdout.flush()
    return stdin.readline().strip()


def confirm(message: str, stdin: TextIO, stdout: TextIO) -> bool:
    response = prompt(message, stdin, stdout).lower()
    return response in {"y", "yes"}


def handle_connect(args: argparse.Namespace, stdin: TextIO, stdout: TextIO, stderr: TextIO) -> int:
    address = args.address or prompt("Enter wallet address: ", stdin, stdout)
    if not is_valid_wallet_address(address):
        stderr.write("Error: wallet address must match 0x followed by 40 hexadecimal characters.\n")
        return 1

    try:
        config = load_config()
    except (OSError, ValueError) as exc:
        stderr.write(f"Error: {exc}\n")
        return 1

    existing_wallet = get_stored_wallet(config)
    if existing_wallet:
        stdout.write(f"Warning: wallet already connected: {existing_wallet}\n")
        if not confirm("Overwrite existing wallet? [y/N]: ", stdin, stdout):
            stdout.write("Wallet connection unchanged.\n")
            return 1

    config[WALLET_KEY] = address
    try:
        save_config(config)
    except OSError as exc:
        stderr.write(f"Error: {exc}\n")
        return 1
    stdout.write(f"Connected wallet: {address}\n")
    return 0


def handle_show(stdout: TextIO, stderr: TextIO) -> int:
    try:
        config = load_config()
    except (OSError, ValueError) as exc:
        stderr.write(f"Error: {exc}\n")
        return 1

    wallet = get_stored_wallet(config)
    if not wallet:
        stderr.write("No wallet connected. Run `ubounty wallet connect` to add one.\n")
        return 1

    stdout.write(f"Connected wallet: {wallet}\n")
    return 0


def handle_disconnect(stdin: TextIO, stdout: TextIO, stderr: TextIO) -> int:
    try:
        config = load_config()
    except (OSError, ValueError) as exc:
        stderr.write(f"Error: {exc}\n")
        return 1

    wallet = get_stored_wallet(config)
    if not wallet:
        stderr.write("No wallet connected. Run `ubounty wallet connect` to add one.\n")
        return 1

    if not confirm(f"Disconnect wallet {wallet}? [y/N]: ", stdin, stdout):
        stdout.write("Wallet connection unchanged.\n")
        return 1

    config.pop(WALLET_KEY, None)
    try:
        save_config(config)
    except OSError as exc:
        stderr.write(f"Error: {exc}\n")
        return 1
    stdout.write("Wallet disconnected.\n")
    return 0


def main(argv: list[str] | None = None, stdin: TextIO | None = None, stdout: TextIO | None = None, stderr: TextIO | None = None) -> int:
    import sys

    stdin = stdin or sys.stdin
    stdout = stdout or sys.stdout
    stderr = stderr or sys.stderr

    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command != "wallet" or args.wallet_command is None:
        parser.print_help(stderr)
        return 1

    if args.wallet_command == "connect":
        return handle_connect(args, stdin, stdout, stderr)
    if args.wallet_command == "show":
        return handle_show(stdout, stderr)
    if args.wallet_command == "disconnect":
        return handle_disconnect(stdin, stdout, stderr)

    parser.print_help(stderr)
    return 1


def run() -> int:
    return main()
