import { FileError } from './errors.ts';
import type { FileShape, FileStore, KeySpec, OpenFile, OpenMode } from './files.ts';

/** `blocked` stands for a path that exists but cannot be opened. */
export type Content = string | 'blocked-path';
export const BLOCKED = 'blocked-path';

function split(content: string, length: number): string[] {
  const records: string[] = [];
  for (let at = 0; at < content.length; at += length) records.push(content.slice(at, at + length));
  return records;
}

function keyOf(record: string, key: KeySpec): string {
  return record.slice(key.offset, key.offset + key.length);
}

/** A plain file: records in the order they were written. */
class SequentialFile implements OpenFile {
  readonly #records: string[];
  #next = 0;

  constructor(records: string[]) {
    this.#records = records;
  }

  readNext(): string | undefined {
    return this.#records[this.#next++];
  }

  readByKey(): never {
    throw new Error('a sequential file has no key');
  }

  write(record: string): void {
    this.#records.push(record);
  }

  rewrite(): never {
    throw new Error('a sequential file cannot be rewritten');
  }

  close(): void {}
}

/** A keyed file: records in key order, one record per key. */
class KeyedFile implements OpenFile {
  readonly #name: string;
  readonly #records: string[];
  readonly #key: KeySpec;
  readonly #byKey: Map<string, number>;
  #next = 0;

  constructor(name: string, records: string[], key: KeySpec) {
    this.#name = name;
    this.#records = records;
    this.#key = key;
    this.#byKey = new Map(records.map((record, index) => [keyOf(record, key), index]));
  }

  readNext(): string | undefined {
    return this.#records[this.#next++];
  }

  readByKey(key: string, by?: KeySpec): string | undefined {
    if (by) return this.#records.find((record) => keyOf(record, by) === key);
    const index = this.#byKey.get(key);
    return index === undefined ? undefined : this.#records[index];
  }

  write(record: string): void {
    const key = keyOf(record, this.#key);
    if (this.#byKey.has(key)) throw new FileError(this.#name, '22');
    this.#byKey.set(key, this.#records.push(record) - 1);
  }

  rewrite(record: string): void {
    const index = this.#byKey.get(keyOf(record, this.#key));
    if (index === undefined) throw new FileError(this.#name, '23');
    this.#records[index] = record;
  }

  close(): void {}
}

export class MemoryStore implements FileStore {
  readonly #files = new Map<string, { records: string[]; key?: KeySpec }>();
  readonly #blocked = new Set<string>();

  /** Put a file in place before a job runs. */
  put(name: string, content: Content, recordLength: number, key?: KeySpec): void {
    if (content === BLOCKED) this.#blocked.add(name);
    else this.#files.set(name, { records: split(content, recordLength), key });
  }

  /** The file's content, with keyed files in key order; undefined if it does not exist. */
  get(name: string): string | undefined {
    return this.#sorted(name)?.records.join('');
  }

  open(name: string, mode: OpenMode, shape: FileShape): OpenFile {
    if (this.#blocked.has(name)) {
      throw new FileError(name, shape.key ? '30' : '37');
    }
    if (mode === 'output') this.#files.set(name, { records: [], key: shape.key });
    const file = this.#sorted(name);
    if (!file) throw new FileError(name, '35');
    return shape.key ? new KeyedFile(name, file.records, shape.key) : new SequentialFile(file.records);
  }

  /** Records added by an earlier job sit at the end; the next job must see them in key order. */
  #sorted(name: string) {
    const file = this.#files.get(name);
    const key = file?.key;
    if (key) file.records.sort((a, b) => (keyOf(a, key) < keyOf(b, key) ? -1 : 1));
    return file;
  }
}
