import { InvalidAmount } from './errors.ts';
import { fitDigits, type Hundredths } from './money.ts';

const PLUS = '{ABCDEFGHI';
const MINUS = '}JKLMNOPQR';

/** Zoned decimal: one digit per byte, with the sign folded into the last byte. */
export function decodeZoned(text: string, field: string): Hundredths {
  const last = text.at(-1)!;
  const negative = MINUS.includes(last);
  const lastDigit = negative ? MINUS.indexOf(last) : PLUS.includes(last) ? PLUS.indexOf(last) : last;
  const digits = text.slice(0, -1) + lastDigit;
  if (!/^\d+$/.test(digits)) throw new InvalidAmount(field, text);
  return negative ? -BigInt(digits) : BigInt(digits);
}

export function encodeZoned(value: Hundredths, width: number): string {
  const magnitude = value < 0n ? -value : value;
  const digits = fitDigits(magnitude, width).toString().padStart(width, '0');
  return digits.slice(0, -1) + (value < 0n ? MINUS : PLUS)[Number(digits.at(-1))];
}

/** Packed decimal: two digits per byte, with the sign in the last half byte. */
export function encodePacked(value: Hundredths, width: number): string {
  const magnitude = value < 0n ? -value : value;
  const evenWidth = width % 2 === 0 ? width + 1 : width;
  const digits = fitDigits(magnitude, width).toString().padStart(evenWidth, '0');
  return Buffer.from(digits + (value < 0n ? 'd' : 'c'), 'hex').toString('latin1');
}
