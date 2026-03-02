from __future__ import annotations

import json
import os
from pathlib import Path

ADDRESS_LENGTH = 42
WALLET_KEY = "wallet_address"


def get_config_path() -> Path:
    override = os.environ.get("UBOUNTY_CONFIG_PATH")
    if override:
        return Path(override).expanduser()
    return Path.home() / ".ubounty" / "config.json"


def is_valid_wallet_address(address: str) -> bool:
    if len(address) != ADDRESS_LENGTH or not address.startswith("0x"):
        return False
    try:
        int(address[2:], 16)
    except ValueError:
        return False
    return True


def load_config(path: Path | None = None) -> dict:
    config_path = path or get_config_path()
    if not config_path.exists():
        return {}

    with config_path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)

    if not isinstance(data, dict):
        raise ValueError("Config file must contain a JSON object.")
    return data


def save_config(config: dict, path: Path | None = None) -> None:
    config_path = path or get_config_path()
    config_path.parent.mkdir(parents=True, exist_ok=True)
    with config_path.open("w", encoding="utf-8") as handle:
        json.dump(config, handle, indent=2, sort_keys=True)
        handle.write("\n")


def get_stored_wallet(config: dict) -> str | None:
    wallet = config.get(WALLET_KEY)
    if isinstance(wallet, str) and wallet:
        return wallet
    return None
