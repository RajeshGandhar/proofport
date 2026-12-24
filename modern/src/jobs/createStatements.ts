import { CapacityExceeded, JobStopped } from '../lib/errors.ts';
import { fitDigits, formatWithSpaces, formatWithZeros, type Hundredths } from '../lib/money.ts';
import { JobFile, type Job, type StopRule } from '../lib/job.ts';
import { Layout, text, zoned, type RecordOf } from '../lib/layout.ts';
import {
  accountLayout, cardLinkLayout, customerLayout, shapes, transactionLayout,
  type Account, type Customer,
} from '../records/index.ts';
import { endOfStatement, startOfStatement, transactionRow } from './statementHtml.ts';

const TEXT_WIDTH = 80;
const HTML_WIDTH = 100;
/** The code the old program ends with when a file fails. */
const STATEMENT_ABEND = 998;

/** The old program held a day's transactions in a table of this size and corrupted them beyond it. */
const MAX_CARDS = 51;
const MAX_TRANSACTIONS_PER_CARD = 10;

/** A posted transaction with the card number moved to the front, so the file is in card order. */
export const transactionByCardLayout = new Layout('transactionByCard', {
  cardNumber: text(16),
  id: text(16),
  typeAndCategory: text(6),
  source: text(10),
  description: text(100),
  amount: zoned(11),
  rest: text(191),
});
type CardTransaction = RecordOf<typeof transactionByCardLayout>;

export function byCardRecord(raw: string): string {
  const { cardNumber } = transactionLayout.offsets;
  const after = cardNumber + transactionLayout.fields.cardNumber.length;
  // The sort step of the old job copies 50 bytes from here and leaves the last 22 blank.
  return raw.slice(cardNumber, after) + raw.slice(0, cardNumber) + raw.slice(after, after + 50) + ' '.repeat(22);
}

export interface Statement {
  readonly accountId: string;
  readonly name: string;
  readonly address: readonly [string, string, string];
  readonly balance: string;
  readonly creditScore: string;
}

/** Print one statement per card, as plain text and as HTML. */
export function createStatements(job: Job): number {
  const files = openOutputs(job);
  const transactionFile = openInput(job, 'TRNXFILE', shapes.transactionsByCard);
  const byCard = readTransactions(transactionFile);
  const inputs = {
    cardLinks: openInput(job, 'XREFFILE', shapes.cardLinks),
    customers: openInput(job, 'CUSTFILE', shapes.customers),
    accounts: openInput(job, 'ACCTFILE', shapes.accounts),
  };

  for (const raw of inputs.cardLinks.records()) {
    const link = cardLinkLayout.parse(raw);
    const customer = customerLayout.parse(mustFind(inputs.customers, link.customerId, 'CUSTFILE'));
    const account = accountLayout.parse(mustFind(inputs.accounts, link.accountId, 'ACCTFILE'));
    const transactions = byCard.get(link.cardNumber) ?? [];
    writeStatement(describeStatement(customer, account), transactions, files.text, files.html);
  }

  [transactionFile, ...Object.values(inputs)].forEach((file) => file.close());
  Object.values(files).forEach((file) => file.close());
  return 0;
}

const failure: StopRule = (message, status) =>
  new JobStopped(STATEMENT_ABEND, message, `RETURN CODE: ${status}`, 'ABENDING PROGRAM');

function openOutputs({ store }: Job) {
  const output = (name: string, recordLength: number) =>
    new JobFile(store, name, 'output', { recordLength }, { open: `ERROR OPENING ${name}` });
  return { text: output('STMTFILE', TEXT_WIDTH), html: output('HTMLFILE', HTML_WIDTH) };
}

function openInput({ store }: Job, name: string, shape: typeof shapes.accounts): JobFile {
  return new JobFile(store, name, 'input', shape, {
    open: `ERROR OPENING ${name}`,
    read: `ERROR READING ${name}`,
    close: `ERROR CLOSING ${name}`,
  }, failure);
}

function readTransactions(file: JobFile): Map<string, CardTransaction[]> {
  const byCard = new Map<string, CardTransaction[]>();
  for (const raw of file.records()) {
    const transaction = transactionByCardLayout.parse(raw);
    const group = byCard.get(transaction.cardNumber);
    if (group) group.push(transaction);
    else byCard.set(transaction.cardNumber, [transaction]);
    checkCapacity(byCard, transaction.cardNumber);
  }
  // Kept from the old system: a day without any transactions is treated as a read failure.
  if (byCard.size === 0) throw failure('ERROR READING TRNXFILE', '10');
  return byCard;
}

function checkCapacity(byCard: Map<string, CardTransaction[]>, cardNumber: string): void {
  if (byCard.size > MAX_CARDS) {
    throw new CapacityExceeded(`MORE THAN ${MAX_CARDS} CARDS WITH TRANSACTIONS`);
  }
  if (byCard.get(cardNumber)!.length > MAX_TRANSACTIONS_PER_CARD) {
    throw new CapacityExceeded(`MORE THAN ${MAX_TRANSACTIONS_PER_CARD} TRANSACTIONS ON CARD ${cardNumber}`);
  }
}

function mustFind(file: JobFile, key: string, name: string): string {
  const record = file.find(key);
  if (record === undefined) throw failure(`ERROR READING ${name}`, '23');
  return record;
}

/** Everything before the first space, so a name part or city of two words loses the second. */
const firstWord = (value: string) => value.split(' ', 1)[0]!;
const words = (width: number, ...parts: string[]) =>
  parts.map((part) => `${firstWord(part)} `).join('').padEnd(width).slice(0, width);

function describeStatement(customer: Customer, account: Account): Statement {
  return {
    accountId: account.id.padEnd(20),
    name: words(75, customer.firstName, customer.middleName, customer.lastName),
    address: [
      customer.addressLine1,
      customer.addressLine2,
      words(80, customer.city, customer.state, customer.country, customer.postcode),
    ],
    balance: formatWithZeros(account.balance, 9),
    creditScore: customer.creditScore.padEnd(20),
  };
}

function writeStatement(
  statement: Statement, transactions: readonly CardTransaction[], textFile: JobFile, htmlFile: JobFile,
): void {
  const printText = (lines: string[]) => lines.forEach((line) => textFile.write(line.padEnd(TEXT_WIDTH)));
  const printHtml = (lines: string[]) => lines.forEach((line) => htmlFile.write(line.padEnd(HTML_WIDTH)));

  printText(textHeading(statement));
  printHtml(startOfStatement(statement));
  let total: Hundredths = 0n;
  for (const { id, description, amount } of transactions) {
    const details = description.slice(0, 49);
    const printed = formatWithSpaces(amount, 9);
    printText([`${id} ${details}$${printed}`]);
    printHtml(transactionRow(id, details, printed));
    total = fitDigits(total + amount, 11);
  }
  printText([RULE, `${'Total EXP:'.padEnd(66)}$${formatWithSpaces(total, 9)}`, banner('END OF STATEMENT', 32)]);
  printHtml(endOfStatement());
}

const RULE = '-'.repeat(TEXT_WIDTH);
const banner = (title: string, stars: number) => '*'.repeat(stars) + title + '*'.repeat(stars);

function textHeading({ name, address, accountId, balance, creditScore }: Statement): string[] {
  return [
    banner('START OF STATEMENT', 31),
    name,
    ...address,
    RULE,
    ' '.repeat(33) + 'Basic Details',
    RULE,
    `Account ID         :${accountId}`,
    `Current Balance    :${balance}`,
    `FICO Score         :${creditScore}`,
    RULE,
    ' '.repeat(30) + 'TRANSACTION SUMMARY ',
    RULE,
    `${'Tran ID'.padEnd(16)}${'Tran Details'.padEnd(51)}  Tran Amount`,
    RULE,
  ];
}
