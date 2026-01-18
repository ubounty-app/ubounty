"""Main CLI entry point for ubounty."""

import click

from ubounty.browse import browse
from ubounty.wallet import wallet


@click.group()
@click.version_option()
def main():
    """Ubounty CLI - Discover and claim bounties from your terminal."""
    pass


main.add_command(browse)
main.add_command(wallet)


if __name__ == "__main__":
    main()
