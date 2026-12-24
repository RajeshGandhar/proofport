import assert from 'node:assert/strict';
import { test } from 'node:test';
import { decodeZoned, encodePacked, encodeZoned } from '../src/lib/amountCodec.ts';
import { InvalidAmount } from '../src/lib/errors.ts';
import { fitDigits, formatGrouped, formatWithSpaces, formatWithZeros, monthlyInterest } from '../src/lib/money.ts';

test('zoned amounts keep their sign in the last byte', () => {
  assert.equal(decodeZoned('0000005047G', 'x'), 50477n);
  assert.equal(decodeZoned('0000009190}', 'x'), -91900n);
  assert.equal(decodeZoned('00000050477', 'x'), 50477n);
  for (const value of [0n, 1n, -1n, 10n, -10n, 99_999_999_999n, -99_999_999_999n]) {
    assert.equal(decodeZoned(encodeZoned(value, 11), 'x'), value);
  }
});

test('an amount that is not digits is refused with its bytes', () => {
  assert.throws(() => decodeZoned('      ', 'rate.yearlyRate'), new InvalidAmount('rate.yearlyRate', '      '));
});

test('packed amounts hold two digits per byte and end in the sign', () => {
  assert.equal(Buffer.from(encodePacked(-250000n, 12), 'latin1').toString('hex'), '0000000250000d');
  assert.equal(Buffer.from(encodePacked(252500n, 12), 'latin1').toString('hex'), '0000000252500c');
});

test('overflow drops the highest digits and keeps the sign', () => {
  assert.equal(fitDigits(123_45n, 4), 2345n);
  assert.equal(fitDigits(-123_45n, 4), -2345n);
});

test('interest is cut to the cent, never rounded', () => {
  assert.equal(monthlyInterest(100_00n, 15_00n), 1_25n);
  assert.equal(monthlyInterest(99_99n, 19_99n), 1_66n); // 1.6656675
  assert.equal(monthlyInterest(-99_99n, 19_99n), -1_66n);
});

test('printed amounts', () => {
  assert.equal(formatWithZeros(-1234n, 9), '000000012.34-');
  assert.equal(formatWithSpaces(5n, 9), '         .05 ');
  assert.equal(formatGrouped(123_456_789n, '+'), '+  1,234,567.89');
  assert.equal(formatGrouped(0n, ' '), ' '.repeat(15));
});
