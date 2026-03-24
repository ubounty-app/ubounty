import { Command } from 'commander';
import chalk from 'chalk';
import ora from 'ora';
import axios from 'axios';

const API_BASE = 'https://ubounty.ai/api';

interface Bounty {
  id: string;
  title: string;
  amount: number;
  repo: string;
  language?: string;
  difficulty?: string;
  url: string;
}

export const browseCommand = new Command('browse')
  .description('Browse available bounties')
  .option('-l, --language <lang>', 'Filter by programming language')
  .option('--min <amount>', 'Minimum bounty amount', parseFloat)
  .option('--max <amount>', 'Maximum bounty amount', parseFloat)
  .option('-d, --difficulty <level>', 'Filter by difficulty (easy/medium/hard)')
  .option('--limit <num>', 'Limit number of results', parseInt, 20)
  .action(async (options) => {
    const spinner = ora('Fetching bounties...').start();

    try {
      const params: Record<string, string | number> = {
        limit: options.limit
      };

      if (options.language) params.language = options.language;
      if (options.min) params.minAmount = options.min;
      if (options.max) params.maxAmount = options.max;
      if (options.difficulty) params.difficulty = options.difficulty;

      const response = await axios.get(`${API_BASE}/bounties`, { params });
      const bounties: Bounty[] = response.data.bounties || [];

      spinner.stop();

      if (bounties.length === 0) {
        console.log(chalk.yellow('No bounties found matching your criteria.'));
        return;
      }

      console.log(chalk.bold.green(`\n📋 Found ${bounties.length} bounties:\n`));

      bounties.forEach((bounty, index) => {
        const difficultyColor = {
          easy: chalk.green,
          medium: chalk.yellow,
          hard: chalk.red
        }[bounty.difficulty?.toLowerCase() || 'medium'] || chalk.white;

        console.log(chalk.bold(`${index + 1}. ${bounty.title}`));
        console.log(`   ${chalk.cyan('$' + bounty.amount)} USDC`);
        console.log(`   📦 ${chalk.gray(bounty.repo)}`);
        if (bounty.language) {
          console.log(`   💻 ${chalk.blue(bounty.language)}`);
        }
        if (bounty.difficulty) {
          console.log(`   🎯 ${difficultyColor(bounty.difficulty)}`);
        }
        console.log(`   🔗 ${chalk.underline(bounty.url)}`);
        console.log();
      });

    } catch (error: any) {
      spinner.fail('Failed to fetch bounties');
      if (error.response?.status === 404) {
        console.log(chalk.yellow('API endpoint not found. Please check if ubounty.ai API is available.'));
      } else {
        console.error(chalk.red(error.message));
      }
      process.exit(1);
    }
  });