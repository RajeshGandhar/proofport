import type { FileShape } from '../lib/files.ts';
import { Layout, text, zoned, type RecordOf } from '../lib/layout.ts';

export const accountLayout = new Layout('account', {
  id: text(11),
  active: text(1),
  balance: zoned(12),
  creditLimit: zoned(12),
  cashCreditLimit: zoned(12),
  openedOn: text(10),
  expiresOn: text(10),
  reissuedOn: text(10),
  cycleCredit: zoned(12),
  cycleDebit: zoned(12),
  postcode: text(10),
  groupId: text(10),
  unused: text(178),
});
export type Account = RecordOf<typeof accountLayout>;

/** Links a card to its customer and account. */
export const cardLinkLayout = new Layout('cardLink', {
  cardNumber: text(16),
  customerId: text(9),
  accountId: text(11),
  unused: text(14),
});
export type CardLink = RecordOf<typeof cardLinkLayout>;

/** Daily input, posted transactions and interest transactions all use this layout. */
export const transactionLayout = new Layout('transaction', {
  id: text(16),
  typeCode: text(2),
  categoryCode: text(4),
  source: text(10),
  description: text(100),
  amount: zoned(11),
  merchantId: text(9),
  merchantName: text(50),
  merchantCity: text(50),
  merchantPostcode: text(10),
  cardNumber: text(16),
  createdAt: text(26),
  processedAt: text(26),
  unused: text(20),
});
export type Transaction = RecordOf<typeof transactionLayout>;

/** Running total per account, transaction type and category. */
export const categoryBalanceLayout = new Layout('categoryBalance', {
  accountId: text(11),
  typeCode: text(2),
  categoryCode: text(4),
  balance: zoned(11),
  unused: text(22),
});
export type CategoryBalance = RecordOf<typeof categoryBalanceLayout>;

/** Yearly interest rate for an account group, transaction type and category. */
export const interestRateLayout = new Layout('interestRate', {
  groupId: text(10),
  typeCode: text(2),
  categoryCode: text(4),
  yearlyRate: zoned(6),
  unused: text(28),
});

export const transactionTypeLayout = new Layout('transactionType', {
  code: text(2),
  description: text(50),
  unused: text(8),
});

export const transactionCategoryLayout = new Layout('transactionCategory', {
  typeCode: text(2),
  code: text(4),
  description: text(50),
  unused: text(4),
});

export const customerLayout = new Layout('customer', {
  id: text(9),
  firstName: text(25),
  middleName: text(25),
  lastName: text(25),
  addressLine1: text(50),
  addressLine2: text(50),
  city: text(50),
  state: text(2),
  country: text(3),
  postcode: text(10),
  phone1: text(15),
  phone2: text(15),
  taxId: text(9),
  governmentId: text(20),
  dateOfBirth: text(10),
  paymentAccountId: text(10),
  primaryHolder: text(1),
  creditScore: text(3),
  unused: text(168),
});
export type Customer = RecordOf<typeof customerLayout>;

const keyed = (recordLength: number, length: number): FileShape => ({
  recordLength,
  key: { offset: 0, length },
});

export const shapes = {
  accounts: keyed(300, 11),
  cardLinks: keyed(50, 16),
  transactions: keyed(350, 16),
  transactionList: { recordLength: 350 },
  /** Transactions rearranged so that card number then id come first. */
  transactionsByCard: keyed(350, 32),
  categoryBalances: keyed(50, 17),
  interestRates: keyed(50, 16),
  transactionTypes: keyed(60, 2),
  transactionCategories: keyed(60, 6),
  customers: keyed(500, 9),
} satisfies Record<string, FileShape>;
