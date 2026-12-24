import { byCardRecord } from './jobs/createStatements.ts';
import { jobs } from './jobs/index.ts';
import { RenamedStore } from './lib/folderStore.ts';
import type { FileShape, FileStore } from './lib/files.ts';
import { runJob } from './lib/job.ts';
import { shapes, transactionLayout } from './records/index.ts';

/** A job may end with this code (some transactions rejected) and the night still goes on. */
const HIGHEST_GOOD_CODE = 4;

export interface StepResult {
  readonly program: string;
  readonly code: number;
  readonly log: readonly string[];
}

interface Night {
  readonly store: FileStore;
  /** `YYYY-MM-DD-HH.MM.SS.hh0000` */
  readonly timestamp: string;
}

/** Which shared file each program sees under its own file names. */
const FILE_NAMES: Readonly<Record<string, Readonly<Record<string, string>>>> = {
  CBTRN02C: {
    DALYTRAN: 'daily', XREFFILE: 'cardlinks', ACCTFILE: 'accounts', TCATBALF: 'categorybalances',
    TRANFILE: 'posted', DALYREJS: 'rejects',
  },
  CBACT04C: {
    TCATBALF: 'categorybalances', XREFFILE: 'cardlinks', DISCGRP: 'rates', ACCTFILE: 'accounts', TRANSACT: 'interest',
  },
  CBSTM03A: {
    TRNXFILE: 'bycard', XREFFILE: 'cardlinks', CUSTFILE: 'customers', ACCTFILE: 'accounts',
    STMTFILE: 'statements.txt', HTMLFILE: 'statements.html',
  },
  CBTRN03C: {
    TRANFILE: 'forreport', CARDXREF: 'cardlinks', TRANTYPE: 'types', TRANCATG: 'categories',
    DATEPARM: 'daterange', TRANREPT: 'report.txt',
  },
  CBACT01C: { ACCTFILE: 'accounts', OUTFILE: 'extract.flat', ARRYFILE: 'extract.repeating', VBRCFILE: 'extract.variable' },
};

/**
 * One night: post the day's transactions, charge interest, put both together, then print
 * statements and the report and extract the accounts. Stops at the first job that fails.
 */
export function runNight(night: Night): StepResult[] {
  const day = night.timestamp.slice(0, 10);
  const results: StepResult[] = [];
  const run = (program: string, parameter = ''): boolean => {
    const result = runProgram(program, night, parameter);
    results.push(result);
    return result.code <= HIGHEST_GOOD_CODE;
  };
  if (run('CBTRN02C') && run('CBACT04C', day)) {
    arrangeForPrinting(night.store, day);
    void (run('CBSTM03A') && run('CBTRN03C') && run('CBACT01C'));
  }
  return results;
}

function runProgram(program: string, { store, timestamp }: Night, parameter: string): StepResult {
  const log: string[] = [];
  const code = runJob(jobs[program]!, {
    store: new RenamedStore(store, FILE_NAMES[program]!), timestamp, parameter, log: (line) => log.push(line),
  });
  return { program, code, log };
}

/** The sort steps between the programs: all of the day's transactions, by id and by card. */
function arrangeForPrinting(store: FileStore, day: string): void {
  const all = [
    ...readAll(store, 'posted', shapes.transactions),
    ...readAll(store, 'interest', shapes.transactionList),
  ].sort(byText((raw) => raw.slice(0, transactionLayout.fields.id.length)));
  writeAll(store, 'combined', shapes.transactions, all);

  const byCard = all.map(byCardRecord).sort(byText((raw) => raw.slice(0, 32)));
  writeAll(store, 'bycard', shapes.transactionsByCard, byCard);

  const card = (raw: string) => transactionLayout.parse(raw).cardNumber;
  const processedToday = all.filter((raw) => transactionLayout.parse(raw).processedAt.startsWith(day));
  writeAll(store, 'forreport', shapes.transactionList, processedToday.sort(byText(card)));
}

const byText = (key: (raw: string) => string) => (a: string, b: string) => {
  const [left, right] = [key(a), key(b)];
  return left < right ? -1 : left > right ? 1 : 0;
};

function readAll(store: FileStore, name: string, shape: FileShape): string[] {
  const file = store.open(name, 'input', shape);
  const records: string[] = [];
  for (let raw = file.readNext(); raw !== undefined; raw = file.readNext()) records.push(raw);
  file.close();
  return records;
}

function writeAll(store: FileStore, name: string, shape: FileShape, records: readonly string[]): void {
  const file = store.open(name, 'output', shape);
  records.forEach((record) => file.write(record));
  file.close();
}
