import { fitDigits, monthlyInterest, type Hundredths } from '../lib/money.ts';
import { JobFile, stopOnFileError, type Job } from '../lib/job.ts';
import {
  accountLayout, cardLinkLayout, categoryBalanceLayout, interestRateLayout, shapes, transactionLayout,
  type Account, type CategoryBalance, type Transaction,
} from '../records/index.ts';

const NAME = 'CBACT04C';
const DEFAULT_GROUP = 'DEFAULT   ';
const NOT_FOUND = '23';
const NUL = '\0';
const byAccount = { offset: cardLinkLayout.offsets.accountId, length: cardLinkLayout.fields.accountId.length };

interface OpenAccount {
  readonly account: Account;
  readonly cardNumber: string;
  readonly interest: Hundredths;
}

type Files = ReturnType<typeof openFiles>;

/**
 * Charge a month of interest on every category balance, one transaction per balance.
 * The job parameter is the run date and starts every transaction id.
 */
export function calculateInterest(job: Job): number {
  job.log(`START OF EXECUTION OF PROGRAM ${NAME}`);
  const files = openFiles(job);
  let current: OpenAccount | undefined;
  let sequence = 0;

  for (const raw of files.categoryBalances.records()) {
    const total = categoryBalanceLayout.parse(raw);
    job.log(raw);
    if (total.accountId !== current?.account.id) {
      if (current) settle(current, files.accounts);
      current = openAccount(total.accountId, files, job);
    }
    const rate = findRate(current.account.groupId, total, files.rates, job);
    if (rate === 0n) continue;

    const interest = fitDigits(monthlyInterest(total.balance, rate), 11);
    current = { ...current, interest: fitDigits(current.interest + interest, 11) };
    sequence += 1;
    const id = job.parameter + sequence.toString().padStart(6, '0');
    files.interest.write(interestTransaction(id, interest, current, job.timestamp).raw);
  }
  // Kept from the old system: the last account is never settled. Its interest transactions
  // are written, but its balance is not changed and its cycle totals are not reset.

  Object.values(files).forEach((file) => file.close());
  job.log(`END OF EXECUTION OF PROGRAM ${NAME}`);
  return 0;
}

function openFiles({ store }: Job) {
  return {
    categoryBalances: new JobFile(store, 'TCATBALF', 'input', shapes.categoryBalances, {
      open: 'ERROR OPENING TRANSACTION CATEGORY BALANCE',
      read: 'ERROR READING TRANSACTION CATEGORY FILE',
      close: 'ERROR CLOSING TRANSACTION BALANCE FILE',
    }),
    cardLinks: openCardLinks(store),
    rates: new JobFile(store, 'DISCGRP', 'input', shapes.interestRates, {
      open: 'ERROR OPENING DALY REJECTS FILE', // sic: the old message names the wrong file
      read: 'ERROR READING DISCLOSURE GROUP FILE',
      close: 'ERROR CLOSING DISCLOSURE GROUP FILE',
    }),
    accounts: new JobFile(store, 'ACCTFILE', 'update', shapes.accounts, {
      open: 'ERROR OPENING ACCOUNT MASTER FILE',
      read: 'ERROR READING ACCOUNT FILE',
      rewrite: 'ERROR RE-WRITING ACCOUNT FILE',
      close: 'ERROR CLOSING ACCOUNT FILE',
    }),
    interest: new JobFile(store, 'TRANSACT', 'output', shapes.transactionList, {
      open: 'ERROR OPENING TRANSACTION FILE',
      write: 'ERROR WRITING TRANSACTION RECORD',
      close: 'ERROR CLOSING TRANSACTION FILE',
    }),
  };
}

function openCardLinks(store: Job['store']): JobFile {
  return new JobFile(store, 'XREFFILE', 'input', shapes.cardLinks, {
    open: 'ERROR OPENING CROSS REF FILE{status}',
    read: 'ERROR READING XREF FILE',
    close: 'ERROR CLOSING CROSS REF FILE',
  });
}

function openAccount(accountId: string, files: Files, job: Job): OpenAccount {
  const find = (file: JobFile, errorMessage: string, by?: typeof byAccount): string => {
    const record = file.find(accountId, by);
    if (record !== undefined) return record;
    job.log(`ACCOUNT NOT FOUND: ${accountId}`);
    throw stopOnFileError(errorMessage, NOT_FOUND);
  };
  const account = accountLayout.parse(find(files.accounts, 'ERROR READING ACCOUNT FILE'));
  const link = cardLinkLayout.parse(find(files.cardLinks, 'ERROR READING XREF FILE', byAccount));
  return { account, cardNumber: link.cardNumber, interest: 0n };
}

/** The rate for the account's own group, or for the default group if it has none. */
function findRate(groupId: string, total: CategoryBalance, rates: JobFile, job: Job): Hundredths {
  const key = total.typeCode + total.categoryCode;
  const own = rates.find(groupId + key);
  if (own !== undefined) return interestRateLayout.parse(own).yearlyRate;

  job.log('DISCLOSURE GROUP RECORD MISSING');
  job.log('TRY WITH DEFAULT GROUP CODE');
  const fallback = rates.find(DEFAULT_GROUP + key);
  if (fallback === undefined) throw stopOnFileError('ERROR READING DEFAULT DISCLOSURE GROUP', NOT_FOUND);
  return interestRateLayout.parse(fallback).yearlyRate;
}

/** Add the month's interest to the balance and start a new cycle. */
function settle({ account, interest }: OpenAccount, accounts: JobFile): void {
  const balance = account.balance + interest;
  accounts.rewrite(accountLayout.with(account, { balance, cycleCredit: 0n, cycleDebit: 0n }).raw);
}

function interestTransaction(
  id: string, amount: Hundredths, { account, cardNumber }: OpenAccount, timestamp: string,
): Transaction {
  return transactionLayout.create({
    id,
    typeCode: '01',
    categoryCode: '0005',
    source: 'System',
    description: `Int. for a/c ${account.id}`.padEnd(100, NUL),
    amount,
    merchantId: '000000000',
    merchantName: '',
    merchantCity: '',
    merchantPostcode: '',
    cardNumber,
    createdAt: timestamp,
    processedAt: timestamp,
    unused: NUL.repeat(transactionLayout.fields.unused.length),
  });
}
