#!/usr/bin/env python3
"""ubounty CLI - Browse and discover bounties."""

import argparse
import json
import sys
from urllib.request import urlopen, Request
from urllib.error import URLError


API_BASE = "https://ubounty.ai/api"


def fetch_bounties(filters: dict) -> list:
    """Fetch bounties from API with filters."""
    params = []
    if filters.get("language"):
        params.append(f"language={filters['language']}")
    if filters.get("min_amount"):
        params.append(f"minAmount={filters['min_amount']}")
    if filters.get("max_amount"):
        params.append(f"maxAmount={filters['max_amount']}")
    if filters.get("difficulty"):
        params.append(f"difficulty={filters['difficulty']}")
    if filters.get("limit"):
        params.append(f"limit={filters['limit']}")
    if filters.get("offset"):
        params.append(f"offset={filters['offset']}")
    
    query = "&".join(params)
    url = f"{API_BASE}/bounties{'?' + query if query else ''}"
    
    try:
        req = Request(url, headers={"Accept": "application/json"})
        with urlopen(req, timeout=10) as resp:
            return json.load(resp)
    except URLError as e:
        print(f"Error fetching bounties: {e}", file=sys.stderr)
        return []


def format_bounty(b: dict) -> str:
    """Format a single bounty for display."""
    amount = f"${b.get('amount', '?')} USDC"
    title = b.get('title', 'Untitled')[:50]
    repo = b.get('repository', b.get('repo', 'unknown'))
    difficulty = b.get('difficulty', 'medium')
    
    # Color codes for terminal
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    CYAN = "\033[96m"
    RESET = "\033[0m"
    
    diff_color = {"easy": GREEN, "medium": YELLOW, "hard": "\033[91m"}.get(difficulty, "")
    
    return f"{GREEN}{amount:12}{RESET} {diff_color}[{difficulty:6}]{RESET} {CYAN}{repo:30}{RESET} {title}"


def cmd_browse(args):
    """Browse available bounties."""
    filters = {
        "language": args.language,
        "min_amount": args.min_amount,
        "max_amount": args.max_amount,
        "difficulty": args.difficulty,
        "limit": args.limit,
        "offset": (args.page - 1) * args.limit if args.page > 1 else 0,
    }
    
    bounties = fetch_bounties(filters)
    
    if not bounties:
        print("No bounties found matching your criteria.")
        return
    
    # Handle both list and dict with 'data' key
    if isinstance(bounties, dict):
        items = bounties.get("data", bounties.get("bounties", []))
        total = bounties.get("total", len(items))
    else:
        items = bounties
        total = len(items)
    
    print(f"\n{'Amount':12} {'Diff':8} {'Repository':30} Title")
    print("-" * 80)
    
    for b in items:
        print(format_bounty(b))
    
    print(f"\nShowing {len(items)} of {total} bounties")
    if args.page * args.limit < total:
        print(f"Use --page {args.page + 1} to see more")


def main():
    parser = argparse.ArgumentParser(
        prog="ubounty",
        description="Discover and claim bounties from your terminal"
    )
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # browse command
    browse_parser = subparsers.add_parser("browse", help="Browse available bounties")
    browse_parser.add_argument("--language", "-l", help="Filter by language (e.g., python, typescript)")
    browse_parser.add_argument("--min-amount", type=float, dest="min_amount", help="Minimum bounty amount in USDC")
    browse_parser.add_argument("--max-amount", type=float, dest="max_amount", help="Maximum bounty amount in USDC")
    browse_parser.add_argument("--difficulty", "-d", choices=["easy", "medium", "hard"], help="Filter by difficulty")
    browse_parser.add_argument("--limit", type=int, default=20, help="Number of results (default: 20)")
    browse_parser.add_argument("--page", "-p", type=int, default=1, help="Page number for pagination")
    browse_parser.set_defaults(func=cmd_browse)
    
    # wallet commands
    from ubounty.wallet import setup_wallet_parser
    setup_wallet_parser(subparsers)
    
    args = parser.parse_args()
    
    if args.command is None:
        parser.print_help()
        return
    
    # Handle wallet subcommands
    if args.command == "wallet":
        if not hasattr(args, 'func') or args.func is None:
            parser.parse_args(["wallet", "--help"])
            return
    
    args.func(args)


if __name__ == "__main__":
    main()
