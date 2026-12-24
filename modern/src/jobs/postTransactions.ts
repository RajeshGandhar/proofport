import { fitDigits } from '../lib/money.ts';
import { JobFile, stopOnFileError, type Job, type StopRule } from '../lib/job.ts';
import {
  accountLayout, cardLinkLayout, categoryBalanceLayout, shapes, transactionLayout,
  type Account, type CardLink, type CategoryBalance, type Transaction,
} from '../records/index.ts';

const NAME = 'CBTRN02C';
const SOME_REJECTED = 4;
const NUL = '\0';

interface Rejection {
  readonly code: string;
  readonly reason: string;
}

const UNKNOWN_CARD: Rejection = { code: '0100', reason: 'INVALID CARD NUMBER FOUND' };
const UNKNOWN_ACCOUNT: Rejection = { code: '0101', reason: 'ACCOUNT RECORD NOT FOUND' };
const OVER_LIMIT: Rejection = { code: '0102', reason: 'OVERLIMIT TRANSACTION' };
const EXPIRED: Rejection = { code: '0103', reason: 'TRANSACTION RECEIVED AFTER ACCT EXPIRATION' };

const CANNOT_CLOSE_REJECTS = 'ERROR CLOSING DAILY REJECTS FILE';
/** Kept from the old system: if closing the rejects fails, the log shows another file's good status. */
const stopOnRejectsError: StopRule = (message, status) =>
  stopOnFileError(message, message === CANNOT_CLOSE_REJECTS ? '00' : status);

type Decision =
  | { readonly accepted: true; readonly link: CardLink; readonly account: Account }
  | { readonly accepted: false; readonly rejection: Rejection };

/** Post the day's card transactions to accounts and category totals; write the rest as rejects. */
export function postTransactions(job: Job): number {
  job.log(`START OF EXECUTION OF PROGRAM ${NAME}`);
  const files = openFiles(job);
  const categories = new CategoryTotals(files.categoryBalances, job);
  let processed = 0;
  let rejected = 0;

  for (const raw of files.daily.records()) {
    const transaction = transactionLayout.parse(raw);
    processed += 1;
    const decision = decide(transaction, files.cardLinks, files.accounts);
    if (decision.accepted) {
      categories.add(decision.link.accountId, transaction);
      files.accounts.rewrite(applyToAccount(decision.account, transaction).raw);
      files.posted.write(stampPosted(transaction, job.timestamp).raw);
    } else {
      rejected += 1;
      files.rejects.write(raw + decision.rejection.code + decision.rejection.reason.padEnd(76));
    }
  }

  Object.values(files).forEach((file) => file.close());
  job.log(`TRANSACTIONS PROCESSED :${processed.toString().padStart(9, '0')}`);
  job.log(`TRANSACTIONS REJECTED  :${rejected.toString().padStart(9, '0')}`);
  job.log(`END OF EXECUTION OF PROGRAM ${NAME}`);
  return rejected > 0 ? SOME_REJECTED : 0;
}

function openFiles({ store }: Job) {
  return {
    daily: new JobFile(store, 'DALYTRAN', 'input', shapes.transactionList, {
      open: 'ERROR OPENING DALYTRAN',
      read: 'ERROR READING DALYTRAN FILE',
      close: 'ERROR CLOSING DALYTRAN FILE',
    }),
    posted: new JobFile(store, 'TRANFILE', 'output', shapes.transactions, {
      open: 'ERROR OPENING TRANSACTION FILE',
      write: 'ERROR WRITING TO TRANSACTION FILE',
      close: 'ERROR CLOSING TRANSACTION FILE',
    }),
    cardLinks: new JobFile(store, 'XREFFILE', 'input', shapes.cardLinks, {
      open: 'ERROR OPENING CROSS REF FILE',
      close: 'ERROR CLOSING CROSS REF FILE',
    }),
    rejects: new JobFile(store, 'DALYREJS', 'output', { recordLength: 430 }, {
      open: 'ERROR OPENING DALY REJECTS FILE',
      write: 'ERROR WRITING TO REJECTS FILE',
      close: CANNOT_CLOSE_REJECTS,
    }, stopOnRejectsError),
    accounts: new JobFile(store, 'ACCTFILE', 'update', shapes.accounts, {
      open: 'ERROR OPENING ACCOUNT MASTER FILE',
      close: 'ERROR CLOSING ACCOUNT FILE',
    }),
    categoryBalances: new JobFile(store, 'TCATBALF', 'update', shapes.categoryBalances, {
      open: 'ERROR OPENING TRANSACTION BALANCE FILE',
      read: 'ERROR READING TRANSACTION BALANCE FILE',
      write: 'ERROR WRITING TRANSACTION BALANCE FILE',
      rewrite: 'ERROR REWRITING TRANSACTION BALANCE FILE',
      close: 'ERROR CLOSING TRANSACTION BALANCE FILE',
    }),
  };
}

function decide(transaction: Transaction, cardLinks: JobFile, accounts: JobFile): Decision {
  const linkRecord = cardLinks.find(transaction.cardNumber);
  if (linkRecord === undefined) return { accepted: false, rejection: UNKNOWN_CARD };
  const link = cardLinkLayout.parse(linkRecord);

  const accountRecord = accounts.find(link.accountId);
  if (accountRecord === undefined) return { accepted: false, rejection: UNKNOWN_ACCOUNT };
  const account = accountLayout.parse(accountRecord);

  // Both checks always run: a transaction that is over the limit and late is reported as late.
  const rejection = checkExpiry(account, transaction, checkLimit(account, transaction));
  return rejection ? { accepted: false, rejection } : { accepted: true, link, account };
}

/**
 * Kept from the old system: this compares the limit with this cycle's activity, not with the
 * balance owed, and the sum is held in 11 digits, so a huge sum wraps round and can pass.
 */
function checkLimit(account: Account, transaction: Transaction): Rejection | undefined {
  const cycleTotal = fitDigits(account.cycleCredit - account.cycleDebit + transaction.amount, 11);
  return account.creditLimit >= cycleTotal ? undefined : OVER_LIMIT;
}

function checkExpiry(account: Account, transaction: Transaction, earlier: Rejection | undefined) {
  return account.expiresOn >= transaction.createdAt.slice(0, 10) ? earlier : EXPIRED;
}

function applyToAccount(account: Account, { amount }: Transaction): Account {
  const balance = account.balance + amount;
  return amount >= 0n
    ? accountLayout.with(account, { balance, cycleCredit: account.cycleCredit + amount })
    : accountLayout.with(account, { balance, cycleDebit: account.cycleDebit + amount });
}

function stampPosted(transaction: Transaction, processedAt: string): Transaction {
  const { unused } = transactionLayout.fields;
  return transactionLayout.with(transaction, { processedAt, unused: NUL.repeat(unused.length) });
}

/** Adds amounts to the running total for each account, type and category. */
class CategoryTotals {
  readonly #file: JobFile;
  readonly #job: Job;
  /** Kept from the old system: a new total copies the unused bytes of the last total read. */
  #unusedBytes = NUL.repeat(categoryBalanceLayout.fields.unused.length);

  constructor(file: JobFile, job: Job) {
    this.#file = file;
    this.#job = job;
  }

  add(accountId: string, { typeCode, categoryCode, amount }: Transaction): void {
    const key = accountId + typeCode + categoryCode;
    const record = this.#file.find(key);
    if (record === undefined) {
      this.#job.log(`TCATBAL record not found for key : ${key}.. Creating.`);
      const unused = this.#unusedBytes;
      this.#file.write(categoryBalanceLayout.create({ accountId, typeCode, categoryCode, balance: amount, unused }).raw);
      return;
    }
    const total: CategoryBalance = categoryBalanceLayout.parse(record);
    this.#unusedBytes = total.unused;
    this.#file.rewrite(categoryBalanceLayout.with(total, { balance: total.balance + amount }).raw);
  }
}
