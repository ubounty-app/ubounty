# ubounty
Enable maintainers to clear their backlog with one command. Turn "I'll fix this someday" into "Done in 5 minutes."

## CLI

`ubounty` stores a connected wallet address in `~/.ubounty/config.json`. It only stores the public wallet address and never stores private keys or secrets.

### Install

```bash
python -m pip install -e .
```

### Usage

Connect a wallet with an option:

```bash
ubounty wallet connect --address 0x1234567890abcdef1234567890abcdef12345678
```

Connect a wallet interactively:

```bash
ubounty wallet connect
Enter wallet address: 0x1234567890abcdef1234567890abcdef12345678
Connected wallet: 0x1234567890abcdef1234567890abcdef12345678
```

Show the connected wallet:

```bash
ubounty wallet show
Connected wallet: 0x1234567890abcdef1234567890abcdef12345678
```

Disconnect the wallet:

```bash
ubounty wallet disconnect
Disconnect wallet 0x1234567890abcdef1234567890abcdef12345678? [y/N]: y
Wallet disconnected.
```

If a wallet is already connected, `ubounty wallet connect` warns and asks for explicit confirmation before overwriting it.
