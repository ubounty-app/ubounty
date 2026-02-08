# ubounty CLI 🎯

Discover and claim USDC bounties on GitHub from your terminal.

## Installation

```bash
pip install ubounty
```

Or install from source:

```bash
git clone https://github.com/ubounty-app/ubounty
cd ubounty
pip install -e .
```

## Usage

### Browse Bounties

```bash
# List all open bounties
ubounty browse

# Filter by language
ubounty browse --language python

# Filter by amount range
ubounty browse --min-amount 50 --max-amount 200

# Filter by difficulty
ubounty browse --difficulty easy

# Combine filters
ubounty browse --language typescript --min-amount 100 --difficulty medium

# Pagination
ubounty browse --limit 10 --page 2
```

### Example Output

```
Amount       Diff     Repository                     Title
--------------------------------------------------------------------------------
$50 USDC     [easy  ] ubounty-app/ubounty            Add browse command for CLI
$100 USDC    [medium] some-org/some-repo             Implement feature X
$200 USDC    [hard  ] another/project                Complex refactoring task

Showing 3 of 15 bounties
Use --page 2 to see more
```

## Features

- 🔍 **Browse** - Discover available bounties
- 🏷️ **Filter** - By language, amount, difficulty
- 📄 **Paginate** - Handle large result sets
- 🎨 **Color output** - Easy to scan terminal display
- 💳 **Wallet** - Connect your Base wallet for payouts

## Wallet Management

```bash
# Connect your wallet
ubounty wallet connect 0x1234...abcd

# Or connect interactively
ubounty wallet connect

# Show connected wallet
ubounty wallet show

# Disconnect wallet
ubounty wallet disconnect
```

Your wallet address is stored locally in `~/.ubounty/config.json`. Private keys are never stored.

## Coming Soon

- `ubounty claim <issue-url>` - Claim a bounty
- `ubounty status` - Check your claimed bounties

## License

MIT
