/** Where a record's key sits. */
export interface KeySpec {
  readonly offset: number;
  readonly length: number;
}

export interface FileShape {
  readonly recordLength: number;
  readonly key?: KeySpec;
}

export type OpenMode = 'input' | 'output' | 'update';

/** One open file. Every operation throws `FileError` when it fails. */
export interface OpenFile {
  /** The next record in file or key order, or undefined at the end. */
  readNext(): string | undefined;
  /** The record with this key, or undefined. Pass a `KeySpec` to search by another field. */
  readByKey(key: string, by?: KeySpec): string | undefined;
  write(record: string): void;
  rewrite(record: string): void;
  close(): void;
}

/** The place files live: a folder in production, memory in tests. */
export interface FileStore {
  open(name: string, mode: OpenMode, shape: FileShape): OpenFile;
}
