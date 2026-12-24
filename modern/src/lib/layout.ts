import { decodeZoned, encodePacked, encodeZoned } from './amountCodec.ts';
import type { Hundredths } from './money.ts';

/** How one field is stored. Bytes are handled as latin1 strings, one character per byte. */
export interface FieldType<T> {
  readonly length: number;
  decode(bytes: string, field: string): T;
  encode(value: T): string;
}

type Shape = Record<string, FieldType<any>>;
type Values<S extends Shape> = { readonly [K in keyof S]: S[K] extends FieldType<infer T> ? T : never };

/** A record: its raw bytes, plus typed fields that are decoded when they are read. */
export type RecordOf<L> = L extends Layout<infer S> ? Values<S> & { readonly raw: string } : never;

export function text(length: number): FieldType<string> {
  return {
    length,
    decode: (bytes) => bytes,
    encode: (value) => value.padEnd(length).slice(0, length),
  };
}

export function zoned(digits: number): FieldType<Hundredths> {
  return {
    length: digits,
    decode: decodeZoned,
    encode: (value) => encodeZoned(value, digits),
  };
}

/** Written by the account extract; nothing in this system reads packed amounts back. */
export function packed(digits: number): FieldType<Hundredths> {
  return {
    length: Math.floor(digits / 2) + 1,
    decode: () => { throw new Error('packed amounts are write-only here'); },
    encode: (value) => encodePacked(value, digits),
  };
}

export class Layout<S extends Shape> {
  readonly length: number;
  readonly offsets: { readonly [K in keyof S]: number };
  readonly fields: S;
  readonly #prototype: object;

  constructor(name: string, fields: S) {
    this.fields = fields;
    let at = 0;
    const offsets: Record<string, number> = {};
    const properties: PropertyDescriptorMap = {};
    for (const [key, type] of Object.entries(fields)) {
      const start = at;
      offsets[key] = start;
      properties[key] = {
        get(this: { raw: string }) {
          return type.decode(this.raw.slice(start, start + type.length), `${name}.${key}`);
        },
      };
      at += type.length;
    }
    this.length = at;
    this.offsets = offsets as { [K in keyof S]: number };
    this.#prototype = Object.create(null, properties);
  }

  parse(raw: string): RecordOf<Layout<S>> {
    return Object.create(this.#prototype, { raw: { value: raw } });
  }

  /** A copy with some fields replaced; every other byte stays exactly as it was. */
  with(record: { readonly raw: string }, changes: Partial<Values<S>>): RecordOf<Layout<S>> {
    let raw = record.raw;
    for (const [key, value] of Object.entries(changes)) {
      const start = this.offsets[key]!;
      const type = this.fields[key]!;
      raw = raw.slice(0, start) + type.encode(value) + raw.slice(start + type.length);
    }
    return this.parse(raw);
  }

  create(values: Values<S>): RecordOf<Layout<S>> {
    return this.with({ raw: ' '.repeat(this.length) }, values);
  }
}
