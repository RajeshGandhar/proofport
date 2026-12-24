import assert from 'node:assert/strict';
import { test } from 'node:test';
import { jobs } from '../src/jobs/index.ts';
import type { FileShape } from '../src/lib/files.ts';
import { runJob } from '../src/lib/job.ts';
import { MemoryStore } from '../src/lib/memoryStore.ts';
import { encodeZoned } from '../src/lib/amountCodec.ts';
import { runNight } from '../src/nightly.ts';
import { accountLayout, cardLinkLayout, categoryBalanceLayout, shapes, transactionLayout } from '../src/records/index.ts';

const CARD = '4000000000000001';
const ACCOUNT = '00000000001';

const account = (changes = {}) => accountLayout.create({
  id: ACCOUNT, active: 'Y', balance: 0n, creditLimit: 100_00n, cashCreditLimit: 0n, openedOn: '2020-01-01',
  expiresOn: '2024-12-31', reissuedOn: '2024-01-01', cycleCredit: 0n, cycleDebit: 0n, postcode: '', groupId: '',
  unused: '', ...changes,
}).raw;
const purchase = (id: string, amount: bigint, changes = {}) => transactionLayout.create({
  id, typeCode: '01', categoryCode: '0001', source: 'POS', description: 'Tea', amount, merchantId: '1',
  merchantName: 'Shop', merchantCity: 'City', merchantPostcode: '1', cardNumber: CARD,
  createdAt: '2024-02-29 10:00:00', processedAt: '', unused: '', ...changes,
}).raw;
const link = cardLinkLayout.create({ cardNumber: CARD, customerId: '000000001', accountId: ACCOUNT, unused: '' }).raw;

function post(daily: string[], accountRecord = account()) {
  const store = new MemoryStore();
  const put = (name: string, content: string, shape: FileShape) => store.put(name, content, shape.recordLength, shape.key);
  put('DALYTRAN', daily.join(''), shapes.transactionList);
  put('XREFFILE', link, shapes.cardLinks);
  put('ACCTFILE', accountRecord, shapes.accounts);
  put('TCATBALF', '', shapes.categoryBalances);
  const log: string[] = [];
  const timestamp = '2024-02-29-23.30.00.000000';
  const code = runJob(jobs['CBTRN02C']!, { store, timestamp, parameter: '', log: (line) => log.push(line) });
  return { code, log, store };
}

test('a purchase raises the balance, the cycle credit and the category total', () => {
  const { code, store } = post([purchase('T1', 40_00n)]);
  const after = accountLayout.parse(store.get('ACCTFILE')!);
  assert.equal(code, 0);
  assert.deepEqual([after.balance, after.cycleCredit, after.cycleDebit], [40_00n, 40_00n, 0n]);
  assert.equal(categoryBalanceLayout.parse(store.get('TCATBALF')!).balance, 40_00n);
});

test('a purchase up to the limit passes and one cent more is rejected', () => {
  assert.equal(post([purchase('T1', 100_00n)]).code, 0);
  const over = post([purchase('T1', 100_01n)]);
  assert.equal(over.code, 4);
  assert.match(over.store.get('DALYREJS')!, /0102OVERLIMIT TRANSACTION/);
});

test('a transaction that is late and over the limit is reported as late', () => {
  const { store } = post([purchase('T1', 100_01n)], account({ expiresOn: '2024-02-28' }));
  assert.match(store.get('DALYREJS')!, /0103TRANSACTION RECEIVED AFTER/);
});

test('an invalid amount stops the job and names the bytes', () => {
  const broken = purchase('T1', 1n).replace(encodeZoned(1n, 11), '0000000000?');
  const { code, log } = post([broken]);
  assert.equal(code, 16);
  assert.equal(log.at(-1), 'JOB REFUSED: INVALID AMOUNT IN transaction.amount: 303030303030303030303f');
});

test('the night stops at the first job that fails', () => {
  const results = runNight({ store: new MemoryStore(), timestamp: '2024-02-29-23.30.00.000000' });
  assert.deepEqual(results.map(({ program, code }) => [program, code]), [['CBTRN02C', 999]]);
});
