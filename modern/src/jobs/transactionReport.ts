import { fitDigits, formatForLog, formatGrouped, type Hundredths } from '../lib/money.ts';
import { JobFile, stopOnFileError, type Job } from '../lib/job.ts';
import {
  cardLinkLayout, shapes, transactionCategoryLayout, transactionLayout, transactionTypeLayout,
  type Transaction,
} from '../records/index.ts';

const NAME = 'CBTRN03C';
const LINE_WIDTH = 133;
const LINES_PER_PAGE = 20;
const NOT_FOUND = '23';
const NO_AMOUNT = { amount: 0n, processedAt: '' };
const COLUMN_TITLES = 'Transaction ID'.padEnd(17) + 'Account ID'.padEnd(12) + 'Transaction Type'.padEnd(19)
  + 'Tran Category'.padEnd(35) + 'Tran Source'.padEnd(14) + ' ' + '        Amount'.padEnd(16);

interface DateRange {
  readonly from: string;
  readonly to: string;
}

/** Print the transactions of a date range, grouped by card, with page and grand totals. */
export function transactionReport(job: Job): number {
  job.log(`START OF EXECUTION OF PROGRAM ${NAME}`);
  const files = openFiles(job);
  const range = readDateRange(files.dateRange, job);
  if (range) printReport(range, files, job);
  Object.values(files).forEach((file) => file.close());
  job.log(`END OF EXECUTION OF PROGRAM ${NAME}`);
  return 0;
}

type Files = ReturnType<typeof openFiles>;

function openFiles({ store }: Job) {
  return {
    transactions: new JobFile(store, 'TRANFILE', 'input', shapes.transactionList, {
      open: 'ERROR OPENING TRANFILE',
      read: 'ERROR READING TRANSACTION FILE',
      close: 'ERROR CLOSING POSTED TRANSACTION FILE',
    }),
    report: new JobFile(store, 'TRANREPT', 'output', { recordLength: LINE_WIDTH }, {
      open: 'ERROR OPENING REPTFILE',
      write: 'ERROR WRITING REPTFILE',
      close: 'ERROR CLOSING REPORT FILE',
    }),
    cardLinks: new JobFile(store, 'CARDXREF', 'input', shapes.cardLinks, {
      open: 'ERROR OPENING CROSS REF FILE',
      close: 'ERROR CLOSING CROSS REF FILE',
    }),
    types: new JobFile(store, 'TRANTYPE', 'input', shapes.transactionTypes, {
      open: 'ERROR OPENING TRANSACTION TYPE FILE',
      close: 'ERROR CLOSING TRANSACTION TYPE FILE',
    }),
    categories: new JobFile(store, 'TRANCATG', 'input', shapes.transactionCategories, {
      open: 'ERROR OPENING TRANSACTION CATG FILE',
      close: 'ERROR CLOSING TRANSACTION CATG FILE',
    }),
    dateRange: new JobFile(store, 'DATEPARM', 'input', { recordLength: 80 }, {
      open: 'ERROR OPENING DATE PARM FILE',
      read: 'ERROR READING DATEPARM FILE',
      close: 'ERROR CLOSING DATE PARM FILE',
    }),
  };
}

function readDateRange(file: JobFile, job: Job): DateRange | undefined {
  const [record] = file.records();
  if (record === undefined) return undefined;
  const range = { from: record.slice(0, 10), to: record.slice(11, 21) };
  job.log(`Reporting from ${range.from} to ${range.to}`);
  return range;
}

function printReport(range: DateRange, files: Files, job: Job): void {
  const report = new Report(files.report, range);
  const inRange = ({ processedAt }: Pick<Transaction, 'processedAt'>) => {
    const day = processedAt.slice(0, 10);
    return day >= range.from && day <= range.to;
  };
  let last: Pick<Transaction, 'amount' | 'processedAt'> = NO_AMOUNT;
  let card = { number: ' '.repeat(16), accountId: '0'.repeat(11) };

  for (const raw of files.transactions.records()) {
    const transaction = transactionLayout.parse(raw);
    // Kept from the old system: the first transaction outside the range ends the report
    // there and then, without totals. The input is expected to be filtered beforehand.
    if (!inRange(transaction)) return;
    job.log(raw);
    if (transaction.cardNumber !== card.number) {
      report.endCard();
      card = { number: transaction.cardNumber, accountId: findAccountId(transaction.cardNumber, files) };
    }
    report.addDetail(transaction, card.accountId, describe(transaction, files));
    last = transaction;
  }

  if (!inRange(last)) return;
  // Kept from the old system: the last amount is counted twice in the final totals,
  // and the last card gets no card total.
  job.log(`TRAN-AMT ${formatForLog(last.amount, 11)}`);
  job.log(`WS-PAGE-TOTAL${formatForLog(report.pageTotal, 11)}`);
  report.finish(last.amount);
}

function lookUp(file: JobFile, key: string, problem: string): string {
  const record = file.find(key);
  if (record !== undefined) return record;
  throw stopOnFileError(`${problem} : ${key}`, NOT_FOUND);
}

function findAccountId(cardNumber: string, files: Files): string {
  return cardLinkLayout.parse(lookUp(files.cardLinks, cardNumber, 'INVALID CARD NUMBER')).accountId;
}

function describe({ typeCode, categoryCode }: Transaction, files: Files) {
  const type = lookUp(files.types, typeCode, 'INVALID TRANSACTION TYPE');
  const category = lookUp(files.categories, typeCode + categoryCode, 'INVALID TRAN CATG KEY');
  return {
    type: transactionTypeLayout.parse(type).description,
    category: transactionCategoryLayout.parse(category).description,
  };
}

/** Lays out lines and pages and keeps the running totals. */
class Report {
  readonly #file: JobFile;
  readonly #range: DateRange;
  #linesPrinted = 0;
  #started = false;
  #page: Hundredths = 0n;
  #card: Hundredths = 0n;
  #grand: Hundredths = 0n;

  constructor(file: JobFile, range: DateRange) {
    this.#file = file;
    this.#range = range;
  }

  get pageTotal(): Hundredths {
    return this.#page;
  }

  addDetail(t: Transaction, accountId: string, names: { type: string; category: string }): void {
    if (!this.#started) {
      this.#started = true;
      this.#printHeadings();
    }
    if (this.#linesPrinted % LINES_PER_PAGE === 0) {
      this.#endPage();
      this.#printHeadings();
    }
    this.#addAmount(t.amount);
    this.#print([
      t.id, accountId, `${t.typeCode}-${names.type.slice(0, 15)}`,
      `${t.categoryCode}-${names.category.slice(0, 29)}`, `${t.source}   `, formatGrouped(t.amount, ' '),
    ].join(' '));
  }

  endCard(): void {
    if (!this.#started) return;
    this.#print('Account Total'.padEnd(97, '.') + formatGrouped(this.#card, '+'));
    this.#print('-'.repeat(LINE_WIDTH));
    this.#card = 0n;
  }

  finish(lastAmount: Hundredths): void {
    this.#addAmount(lastAmount);
    this.#endPage();
    this.#file.write(`${'Grand Total'.padEnd(97, '.')}${formatGrouped(this.#grand, '+')}`.padEnd(LINE_WIDTH));
  }

  #addAmount(amount: Hundredths): void {
    this.#page = fitDigits(this.#page + amount, 11);
    this.#card = fitDigits(this.#card + amount, 11);
  }

  #endPage(): void {
    this.#print('Page Total '.padEnd(97, '.') + formatGrouped(this.#page, '+'));
    this.#print('-'.repeat(LINE_WIDTH));
    this.#grand = fitDigits(this.#grand + this.#page, 11);
    this.#page = 0n;
  }

  #printHeadings(): void {
    const { from, to } = this.#range;
    this.#print(`${'DALYREPT'.padEnd(38)}${'Daily Transaction Report'.padEnd(41)}Date Range: ${from} to ${to}`);
    this.#print('');
    this.#print(COLUMN_TITLES);
    this.#print('-'.repeat(LINE_WIDTH));
  }

  #print(line: string): void {
    this.#file.write(line.padEnd(LINE_WIDTH));
    this.#linesPrinted += 1;
  }
}
