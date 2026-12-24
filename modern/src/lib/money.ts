/** An exact amount in hundredths: cents for balances, hundredths of a percent for rates. */
export type Hundredths = bigint;

/**
 * Keep only the digits a fixed-width field can hold, dropping the highest ones.
 * The original programs overflow this way, without any warning.
 */
export function fitDigits(value: Hundredths, digits: number): Hundredths {
  return value % 10n ** BigInt(digits);
}

/** One month of interest at a yearly percentage, cut (not rounded) to the cent. */
export function monthlyInterest(balance: Hundredths, yearlyRate: Hundredths): Hundredths {
  return (balance * yearlyRate) / 120_000n;
}

function digitsOf(value: Hundredths, width: number): string {
  const magnitude = value < 0n ? -value : value;
  return magnitude.toString().padStart(width, '0').slice(-width);
}

/** `000000012.34-`: leading zeros, sign at the end. */
export function formatWithZeros(value: Hundredths, wholeDigits: number): string {
  const digits = digitsOf(value, wholeDigits + 2);
  return `${digits.slice(0, wholeDigits)}.${digits.slice(wholeDigits)}${value < 0n ? '-' : ' '}`;
}

/** `       12.34-`: leading spaces, sign at the end. */
export function formatWithSpaces(value: Hundredths, wholeDigits: number): string {
  const text = formatWithZeros(value, wholeDigits);
  const whole = text.slice(0, wholeDigits).replace(/^0+/, '').padStart(wholeDigits);
  return whole + text.slice(wholeDigits);
}

/**
 * `-      1,234.56`: sign first, then nine whole digits grouped by thousands.
 * An amount of exactly zero prints as blanks, sign included when `plus` is a space.
 */
export function formatGrouped(value: Hundredths, plus: '+' | ' '): string {
  const sign = value < 0n ? '-' : plus;
  if (value === 0n) return sign + ' '.repeat(14);
  const digits = digitsOf(value, 11);
  const whole = digits.slice(0, 9).replace(/(\d{3})(\d{3})(\d{3})/, '$1,$2,$3');
  return `${sign}${whole.replace(/^[0,]+/, '').padStart(11)}.${digits.slice(9)}`;
}

/** Digits followed by the sign, the way the job log shows an amount. */
export function formatForLog(value: Hundredths, digits: number): string {
  return digitsOf(value, digits) + (value < 0n ? '-' : '+');
}
