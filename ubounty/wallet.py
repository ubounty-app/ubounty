"""Wallet management for ubounty CLI."""

import json
import os
import re
import sys
from pathlib import Path


CONFIG_DIR = Path.home() / ".ubounty"
CONFIG_FILE = CONFIG_DIR / "config.json"

# Base network uses standard Ethereum addresses
ETH_ADDRESS_PATTERN = re.compile(r"^0x[a-fA-F0-9]{40}$")


def load_config() -> dict:
    """Load config from file."""
    if CONFIG_FILE.exists():
        try:
            return json.loads(CONFIG_FILE.read_text())
        except (json.JSONDecodeError, IOError):
            return {}
    return {}


def save_config(config: dict) -> None:
    """Save config to file."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(config, indent=2))


def validate_address(address: str) -> bool:
    """Validate Ethereum/Base address format."""
    return bool(ETH_ADDRESS_PATTERN.match(address))


def cmd_wallet_connect(args):
    """Connect wallet address."""
    config = load_config()
    existing = config.get("wallet_address")
    
    # Check for existing wallet
    if existing and not args.force:
        print(f"⚠️  Warning: Wallet already connected: {existing}")
        confirm = input("Overwrite? [y/N]: ").strip().lower()
        if confirm != 'y':
            print("Cancelled.")
            return
    
    # Get address from args or prompt
    address = args.address
    if not address:
        address = input("Enter your Base wallet address (0x...): ").strip()
    
    # Validate
    if not validate_address(address):
        print("❌ Invalid address format. Must be 0x followed by 40 hex characters.", file=sys.stderr)
        sys.exit(1)
    
    # Save
    config["wallet_address"] = address
    save_config(config)
    
    print(f"✅ Wallet connected: {address}")
    print(f"   Config saved to: {CONFIG_FILE}")


def cmd_wallet_show(args):
    """Show connected wallet."""
    config = load_config()
    address = config.get("wallet_address")
    
    if not address:
        print("No wallet connected. Run: ubounty wallet connect")
        return
    
    print(f"Connected wallet: {address}")
    print(f"Network: Base (L2)")
    print(f"Config: {CONFIG_FILE}")


def cmd_wallet_disconnect(args):
    """Disconnect wallet."""
    config = load_config()
    
    if not config.get("wallet_address"):
        print("No wallet connected.")
        return
    
    if not args.force:
        confirm = input("Remove wallet connection? [y/N]: ").strip().lower()
        if confirm != 'y':
            print("Cancelled.")
            return
    
    del config["wallet_address"]
    save_config(config)
    print("✅ Wallet disconnected.")


def setup_wallet_parser(subparsers):
    """Setup wallet subcommands."""
    wallet_parser = subparsers.add_parser("wallet", help="Manage wallet connection")
    wallet_sub = wallet_parser.add_subparsers(dest="wallet_command")
    
    # connect
    connect = wallet_sub.add_parser("connect", help="Connect your wallet")
    connect.add_argument("address", nargs="?", help="Wallet address (0x...)")
    connect.add_argument("--force", "-f", action="store_true", help="Overwrite without confirmation")
    connect.set_defaults(func=cmd_wallet_connect)
    
    # show
    show = wallet_sub.add_parser("show", help="Show connected wallet")
    show.set_defaults(func=cmd_wallet_show)
    
    # disconnect
    disconnect = wallet_sub.add_parser("disconnect", help="Disconnect wallet")
    disconnect.add_argument("--force", "-f", action="store_true", help="Skip confirmation")
    disconnect.set_defaults(func=cmd_wallet_disconnect)
    
    return wallet_parser
