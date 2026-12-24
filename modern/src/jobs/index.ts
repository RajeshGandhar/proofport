import type { Job } from '../lib/job.ts';
import { calculateInterest } from './calculateInterest.ts';
import { createStatements } from './createStatements.ts';
import { extractAccounts } from './extractAccounts.ts';
import { postTransactions } from './postTransactions.ts';
import { transactionReport } from './transactionReport.ts';

/** Every job, under the name operators know it by. */
export const jobs: Readonly<Record<string, (job: Job) => number>> = {
  CBTRN02C: postTransactions,
  CBACT04C: calculateInterest,
  CBSTM03A: createStatements,
  CBTRN03C: transactionReport,
  CBACT01C: extractAccounts,
};
