# ubounty CLI

> Enable maintainers to clear their backlog with one command. Turn "I'll fix this someday" into "Done in 5 minutes."

A command-line interface for discovering and claiming UBounty bounties on GitHub.

## Installation

```bash
npm install -g ubounty
```

## Commands

### Browse Bounties

Discover available bounties from the terminal:

```bash
# List all open bounties
ubounty browse

# Filter by language
ubounty browse --language python

# Filter by amount range
ubounty browse --min 50 --max 200

# Filter by difficulty
ubounty browse --difficulty easy

# Limit results
ubounty browse --limit 10
```

### Wallet Management

Connect your wallet to receive USDC payouts:

```bash
# Connect wallet
ubounty wallet connect 0x742d35Cc6634C0532925a3b844Bc454e4438f44e

# Show connected wallet
ubounty wallet show

# Disconnect wallet
ubounty wallet disconnect
```

## Features

- 🔍 Browse bounties by language, amount, and difficulty
- 💼 Secure wallet connection for payouts
- ⚡ Fast and lightweight CLI
- 🔒 No private keys stored - only public addresses

## Requirements

- Node.js 18+
- npm or yarn

## Development

```bash
# Clone the repository
git clone https://github.com/ubounty-app/ubounty.git
cd ubounty

# Install dependencies
npm install

# Build
npm run build

# Run in development
npm run dev
```

## License

MIT

---

Built with ❤️ for the UBounty community