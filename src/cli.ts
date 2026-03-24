#!/usr/bin/env node

import { Command } from 'commander';
import chalk from 'chalk';
import { browseCommand } from './commands/browse';
import { walletCommand } from './commands/wallet';

const program = new Command();

program
  .name('ubounty')
  .description('CLI for discovering and claiming UBounty bounties')
  .version('0.1.0');

// Browse command
program.addCommand(browseCommand);

// Wallet commands
program.addCommand(walletCommand);

program.parse();