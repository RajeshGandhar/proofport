import { CapacityExceeded, FileError, InvalidAmount, JobStopped } from './errors.ts';
import type { FileShape, FileStore, KeySpec, OpenFile, OpenMode } from './files.ts';

export const ABEND_CODE = 999;
export const REFUSED_CODE = 16;

/** What a job needs from the outside world. */
export interface Job {
  readonly store: FileStore;
  /** Run date and time as `YYYY-MM-DD-HH.MM.SS.hh0000`. */
  readonly timestamp: string;
  /** The job parameter, if it takes one. */
  readonly parameter: string;
  log(line: string): void;
}

/** What the log says when each kind of operation on a file fails. `{status}` is filled in. */
export interface FailureMessages {
  readonly open: string;
  readonly read?: string;
  readonly write?: string;
  readonly rewrite?: string;
  readonly close?: string;
}

/** The old four-digit form of a file status: `35` is `0035`; `9x` shows x as a byte value. */
export function describeStatus(status: string): string {
  if (/^[0-8]\d$/.test(status)) return `00${status}`;
  return status[0] + status.charCodeAt(1).toString().padStart(3, '0');
}

export function stopOnFileError(message: string, status: string): JobStopped {
  return new JobStopped(ABEND_CODE, message, `FILE STATUS IS: NNNN${describeStatus(status)}`, 'ABENDING PROGRAM');
}

/** Turns a failure message and a file status into the way the job ends. */
export type StopRule = (message: string, status: string) => JobStopped;

/** An open file whose failures end the job with the message operators already know. */
export class JobFile {
  readonly #file: OpenFile;
  readonly #messages: FailureMessages;
  readonly #stop: StopRule;

  constructor(
    store: FileStore, name: string, mode: OpenMode, shape: FileShape, messages: FailureMessages,
    stop: StopRule = stopOnFileError,
  ) {
    this.#messages = messages;
    this.#stop = stop;
    this.#file = this.#guard(messages.open, () => store.open(name, mode, shape));
  }

  *records(): Generator<string> {
    for (;;) {
      const record = this.#guard(this.#messages.read, () => this.#file.readNext());
      if (record === undefined) return;
      yield record;
    }
  }

  find(key: string, by?: KeySpec): string | undefined {
    return this.#guard(this.#messages.read, () => this.#file.readByKey(key, by));
  }

  write(record: string): void {
    this.#guard(this.#messages.write, () => this.#file.write(record));
  }

  rewrite(record: string): void {
    this.#guard(this.#messages.rewrite, () => this.#file.rewrite(record));
  }

  close(): void {
    this.#guard(this.#messages.close, () => this.#file.close());
  }

  #guard<T>(message: string | undefined, operation: () => T): T {
    try {
      return operation();
    } catch (error) {
      if (!(error instanceof FileError)) throw error;
      const text = (message ?? `ERROR ON FILE ${error.file}`).replace('{status}', error.status);
      throw this.#stop(text, error.status);
    }
  }
}

/** Run a job to its exit code. Expected failures are logged; anything else is a bug and escapes. */
export function runJob(program: (job: Job) => number, job: Job): number {
  try {
    return program(job);
  } catch (error) {
    if (error instanceof JobStopped) {
      error.lines.forEach((line) => job.log(line));
      return error.code;
    }
    if (error instanceof InvalidAmount || error instanceof CapacityExceeded) {
      job.log(`JOB REFUSED: ${error.message}`);
      return REFUSED_CODE;
    }
    throw error;
  }
}
