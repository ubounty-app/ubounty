import { Command } from 'commander';
import chalk from 'chalk';
import Conf from 'conf';

const config = new Conf({
  projectName: 'ubounty',
  configName: 'config'
});

function validateBaseAddress(address: string): boolean {
  // Check if it's a valid Ethereum-style address
  const addressRegex = /^0x[a-fA-F0-9]{40}$/;
  return addressRegex.test(address);
}

export const walletCommand = new Command('wallet')
  .description('Manage wallet connection');

walletCommand
  .command('connect')
  .description('Connect your wallet to receive bounty payouts')
  .argument('[address]', 'Your Base wallet address (0x...)')
  .action(async (address?: string) => {
    if (!address) {
      console.log(chalk.cyan('Enter your Base wallet address to receive USDC payouts:'));
      console.log(chalk.gray('Example: 0x742d35Cc6634C0532925a3b844Bc454e4438f44e'));
      console.log();
      process.exit(0);
    }

    // Validate address
    if (!validateBaseAddress(address)) {
      console.log(chalk.red('❌ Invalid address. Please provide a valid Base wallet address (0x...).'));
      process.exit(1);
    }

    // Check for existing wallet
    const existingWallet = config.get('wallet.address') as string | undefined;
    if (existingWallet && existingWallet !== address) {
      console.log(chalk.yellow(`⚠️  Warning: This will replace your existing wallet: ${existingWallet}`));
    }

    // Save wallet
    config.set('wallet.address', address);
    config.set('wallet.connectedAt', new Date().toISOString());

    console.log(chalk.green('✅ Wallet connected successfully!'));
    console.log(chalk.gray(`   Address: ${address}`));
    console.log(chalk.gray(`   Network: Base Mainnet`));
    console.log();
    console.log(chalk.cyan('You will receive USDC payouts at this address when your PRs are merged.'));
  });

walletCommand
  .command('show')
  .description('Show connected wallet')
  .action(() => {
    const address = config.get('wallet.address') as string | undefined;

    if (!address) {
      console.log(chalk.yellow('No wallet connected.'));
      console.log(chalk.gray('Run `ubounty wallet connect <address>` to connect your wallet.'));
      return;
    }

    const connectedAt = config.get('wallet.connectedAt') as string | undefined;

    console.log(chalk.green('💼 Connected Wallet:'));
    console.log(chalk.bold(`   ${address}`));
    console.log(chalk.gray(`   Network: Base Mainnet`));
    if (connectedAt) {
      console.log(chalk.gray(`   Connected: ${new Date(connectedAt).toLocaleString()}`));
    }
  });

walletCommand
  .command('disconnect')
  .description('Disconnect your wallet')
  .action(() => {
    const address = config.get('wallet.address') as string | undefined;

    if (!address) {
      console.log(chalk.yellow('No wallet connected.'));
      return;
    }

    config.delete('wallet');

    console.log(chalk.green('✅ Wallet disconnected.'));
    console.log(chalk.gray(`   Previous address: ${address}`));
  });