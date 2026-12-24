import { formatForLog, type Hundredths } from '../lib/money.ts';
import { JobFile, type Job } from '../lib/job.ts';
import { Layout, packed, text, zoned } from '../lib/layout.ts';
import { accountLayout, shapes, type Account } from '../records/index.ts';

const NAME = 'CBACT01C';
const NUL = '\0';
/** Written in place of a cycle debit of zero. */
const DEBIT_PLACEHOLDER = 2525_00n;

export const accountExtractLayout = new Layout('accountExtract', {
  id: text(11),
  active: text(1),
  balance: zoned(12),
  creditLimit: zoned(12),
  cashCreditLimit: zoned(12),
  openedOn: text(10),
  expiresOn: text(10),
  reissuedOn: text(10),
  cycleCredit: zoned(12),
  cycleDebit: packed(12),
  groupId: text(10),
});

const balanceEntryLayout = new Layout('balanceEntry', { balance: zoned(12), cycleDebit: packed(12) });

const shortSummaryLayout = new Layout('shortSummary', { id: text(11), active: text(1) });
const longSummaryLayout = new Layout('longSummary', {
  id: text(11),
  balance: zoned(12),
  creditLimit: zoned(12),
  reissuedYear: text(4),
});

/** An entry that was never filled in: its zero balance has no sign, unlike a computed zero. */
const EMPTY_ENTRY = '0'.repeat(12) + balanceEntryLayout.fields.cycleDebit.encode(0n);

/** Write every account in three shapes for other systems: flat, repeating and variable-length. */
export function extractAccounts(job: Job): number {
  job.log(`START OF EXECUTION OF PROGRAM ${NAME}`);
  const files = openFiles(job);
  // Kept from the old system: a cycle debit that is not zero is never written. The field
  // repeats whatever the previous account had there, or zero bytes at the start.
  let debitBytes = NUL.repeat(accountExtractLayout.fields.cycleDebit.length);

  for (const raw of files.accounts.records()) {
    const account = accountLayout.parse(raw);
    logAccount(account, job);
    if (account.cycleDebit === 0n) debitBytes = accountExtractLayout.fields.cycleDebit.encode(DEBIT_PLACEHOLDER);
    files.flat.write(flatRecord(account, debitBytes));
    files.repeating.write(repeatingRecord(account));
    writeVariable(account, files.variable, job);
    job.log(raw);
  }

  files.accounts.close();
  job.log(`END OF EXECUTION OF PROGRAM ${NAME}`);
  return 0;
}

function openFiles({ store }: Job) {
  const output = (name: string, recordLength: number, label: string) =>
    new JobFile(store, name, 'output', { recordLength }, {
      open: `ERROR OPENING ${label}{status}`,
      write: 'ACCOUNT FILE WRITE STATUS IS:{status}',
    });
  return {
    accounts: new JobFile(store, 'ACCTFILE', 'input', shapes.accounts, {
      open: 'ERROR OPENING ACCTFILE',
      read: 'ERROR READING ACCOUNT FILE',
      close: 'ERROR CLOSING ACCOUNT FILE',
    }),
    flat: output('OUTFILE', accountExtractLayout.length, 'OUTFILE'),
    repeating: output('ARRYFILE', 110, 'ARRAYFILE'),
    variable: output('VBRCFILE', 80, 'VBRC FILE'),
  };
}

function logAccount(account: Account, job: Job): void {
  const amount = (value: Hundredths) => formatForLog(value, 12);
  const fields: [string, string][] = [
    ['ACCT-ID', account.id],
    ['ACCT-ACTIVE-STATUS', account.active],
    ['ACCT-CURR-BAL', amount(account.balance)],
    ['ACCT-CREDIT-LIMIT', amount(account.creditLimit)],
    ['ACCT-CASH-CREDIT-LIMIT', amount(account.cashCreditLimit)],
    ['ACCT-OPEN-DATE', account.openedOn],
    ['ACCT-EXPIRAION-DATE', account.expiresOn],
    ['ACCT-REISSUE-DATE', account.reissuedOn],
    ['ACCT-CURR-CYC-CREDIT', amount(account.cycleCredit)],
    ['ACCT-CURR-CYC-DEBIT', amount(account.cycleDebit)],
    ['ACCT-GROUP-ID', account.groupId],
  ];
  fields.forEach(([name, value]) => job.log(`${name.padEnd(24)}:${value}`));
  job.log('-'.repeat(49));
}

function flatRecord(account: Account, debitBytes: string): string {
  const date = account.reissuedOn;
  const { id, active, balance, creditLimit, cashCreditLimit, openedOn, expiresOn, cycleCredit, groupId } = account;
  const record = accountExtractLayout.create({
    id, active, balance, creditLimit, cashCreditLimit, openedOn, expiresOn, cycleCredit, groupId,
    reissuedOn: (date.slice(0, 4) + date.slice(5, 7) + date.slice(8, 10)).padEnd(10, NUL),
    cycleDebit: 0n,
  }).raw;
  const at = accountExtractLayout.offsets.cycleDebit;
  return record.slice(0, at) + debitBytes + record.slice(at + debitBytes.length);
}

/** The balance twice and three fixed sample values: this file is a layout demonstration. */
function repeatingRecord({ id, balance }: Account): string {
  const entries = [
    { balance, cycleDebit: 1005_00n },
    { balance, cycleDebit: 1525_00n },
    { balance: -1025_00n, cycleDebit: -2500_00n },
  ].map((entry) => balanceEntryLayout.create(entry).raw);
  return id + entries.join('') + EMPTY_ENTRY.repeat(2) + ' '.repeat(4);
}

function writeVariable(account: Account, file: JobFile, job: Job): void {
  const { id, active, balance, creditLimit, reissuedOn } = account;
  const short = shortSummaryLayout.create({ id, active }).raw;
  const long = longSummaryLayout.create({ id, balance, creditLimit, reissuedYear: reissuedOn.slice(0, 4) }).raw;
  job.log(`VBRC-REC1:${short}`);
  job.log(`VBRC-REC2:${long}`);
  [short, long].forEach((record) => file.write(withLengthPrefix(record)));
}

/** Variable-length records carry a four-byte prefix: length, then two zero bytes. */
function withLengthPrefix(record: string): string {
  return String.fromCharCode(record.length >> 8, record.length & 255) + NUL + NUL + record;
}
