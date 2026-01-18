# ubounty

Enable maintainers to clear their backlog with one command. Turn "I'll fix this someday" into "Done in 5 minutes."

## Installation

```bash
# Install from source
pip install -e .

# Or with pipx (recommended)
pipx install .
```

## Usage

### Browse Bounties

Discover open bounties from GitHub:

```bash
# List all bounties
ubounty browse

# Filter by programming language
ubounty browse --language python

# Filter by minimum amount
ubounty browse --min-amount 100

# Filter by difficulty
ubounty browse --difficulty easy

# Combine filters
ubounty browse --language javascript --min-amount 50 --max-amount 500

# Pagination
ubounty browse --page 2 --per-page 20
```

### Wallet Management

Connect your wallet to receive bounty payouts:

```bash
# Connect a wallet (interactive)
ubounty wallet connect

# Connect with flags
ubounty wallet connect --address 0x123... --type ethereum

# Show connected wallet
ubounty wallet show

# Disconnect wallet
ubounty wallet disconnect
```

## Features

### Browse Command
- 🔍 Search GitHub for bounty-labeled issues
- 🏷️ Filter by language, amount, and difficulty
- 📊 Clean table output with rich formatting
- 📄 Pagination support for large result sets

### Wallet Command
- 🔐 Secure local storage (~/.ubounty/wallet.json)
- ✅ Address format validation
- 🔗 Support for Ethereum, Solana, Bitcoin, and custom wallets
- ⚠️ Overwrite protection with confirmation prompts

## Development

```bash
# Clone the repo
git clone https://github.com/ubounty-app/ubounty.git
cd ubounty

# Install in development mode
pip install -e ".[dev]"

# Run the CLI
ubounty --help
```

## License

MIT
