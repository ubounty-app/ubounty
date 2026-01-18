"""Wallet connection flow for CLI."""

import os
import json
from typing import Optional, Dict
import click
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm

console = Console()

# Config directory
CONFIG_DIR = Path.home() / ".ubounty"
WALLET_FILE = CONFIG_DIR / "wallet.json"


def get_wallet_config() -> Optional[Dict]:
    """Load existing wallet configuration."""
    if not WALLET_FILE.exists():
        return None
    
    try:
        with open(WALLET_FILE, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return None


def save_wallet_config(config: dict) -> bool:
    """Save wallet configuration to disk."""
    try:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        with open(WALLET_FILE, "w") as f:
            json.dump(config, f, indent=2)
        # Secure the file (readable only by owner)
        os.chmod(WALLET_FILE, 0o600)
        return True
    except IOError as e:
        console.print(f"[red]Error saving wallet: {e}[/red]")
        return False


def validate_address(address: str, wallet_type: str) -> bool:
    """Basic validation of wallet address format."""
    if wallet_type == "ethereum":
        # Ethereum addresses start with 0x and are 42 chars
        return address.startswith("0x") and len(address) == 42
    elif wallet_type == "solana":
        # Solana addresses are base58, typically 32-44 chars
        return len(address) >= 32 and len(address) <= 44
    elif wallet_type == "bitcoin":
        # Bitcoin addresses vary, basic check
        return len(address) >= 26 and len(address) <= 62
    return True  # Accept unknown types


@click.group()
def wallet():
    """Manage wallet connection for receiving payouts."""
    pass


@wallet.command("connect")
@click.option("--address", "-a", help="Wallet address")
@click.option("--type", "-t", "wallet_type", 
              type=click.Choice(["ethereum", "solana", "bitcoin", "other"]),
              help="Wallet type")
@click.option("--force", "-f", is_flag=True, help="Overwrite existing wallet without confirmation")
def connect(address: Optional[str], wallet_type: Optional[str], force: bool):
    """Connect a wallet to receive bounty payouts.
    
    Your wallet address is stored locally in ~/.ubounty/wallet.json
    
    Examples:
    
      ubounty wallet connect
      ubounty wallet connect --address 0x123... --type ethereum
    """
    existing = get_wallet_config()
    
    # Check for existing wallet
    if existing and not force:
        console.print(Panel(
            f"[yellow]⚠️ Existing wallet found:[/yellow]\n"
            f"  Type: {existing.get('type', 'unknown')}\n"
            f"  Address: {existing.get('address', 'N/A')[:20]}...",
            title="Warning"
        ))
        if not Confirm.ask("Do you want to overwrite this wallet?"):
            console.print("[dim]Wallet connection cancelled.[/dim]")
            return
    
    # Get wallet type
    if not wallet_type:
        wallet_type = Prompt.ask(
            "Select wallet type",
            choices=["ethereum", "solana", "bitcoin", "other"],
            default="ethereum"
        )
    
    # Get wallet address
    if not address:
        address = Prompt.ask("Enter your wallet address")
    
    # Validate address
    if not validate_address(address, wallet_type):
        console.print(f"[red]⚠️ Warning: Address format doesn't match typical {wallet_type} addresses.[/red]")
        if not Confirm.ask("Continue anyway?"):
            console.print("[dim]Wallet connection cancelled.[/dim]")
            return
    
    # Save wallet
    config = {
        "type": wallet_type,
        "address": address,
        "connected_at": __import__("datetime").datetime.now().isoformat(),
    }
    
    if save_wallet_config(config):
        console.print(Panel(
            f"[green]✅ Wallet connected successfully![/green]\n\n"
            f"  Type: {wallet_type}\n"
            f"  Address: {address[:20]}...{address[-6:]}\n"
            f"  Stored at: {WALLET_FILE}",
            title="Success"
        ))
    else:
        console.print("[red]Failed to save wallet configuration.[/red]")


@wallet.command("show")
def show():
    """Display currently connected wallet."""
    config = get_wallet_config()
    
    if not config:
        console.print(Panel(
            "[yellow]No wallet connected.[/yellow]\n\n"
            "Use [bold]ubounty wallet connect[/bold] to add one.",
            title="Wallet Status"
        ))
        return
    
    address = config.get("address", "N/A")
    console.print(Panel(
        f"[green]✅ Wallet connected[/green]\n\n"
        f"  Type: {config.get('type', 'unknown')}\n"
        f"  Address: {address}\n"
        f"  Connected: {config.get('connected_at', 'N/A')[:10]}",
        title="Wallet Status"
    ))


@wallet.command("disconnect")
@click.option("--force", "-f", is_flag=True, help="Skip confirmation")
def disconnect(force: bool):
    """Remove connected wallet."""
    config = get_wallet_config()
    
    if not config:
        console.print("[dim]No wallet to disconnect.[/dim]")
        return
    
    if not force:
        if not Confirm.ask("Are you sure you want to disconnect your wallet?"):
            console.print("[dim]Cancelled.[/dim]")
            return
    
    try:
        WALLET_FILE.unlink()
        console.print("[green]✅ Wallet disconnected successfully.[/green]")
    except IOError as e:
        console.print(f"[red]Error disconnecting: {e}[/red]")
