/** A file operation failed. `status` is the two-character file status of the old system. */
export class FileError extends Error {
  readonly status: string;
  readonly file: string;

  constructor(file: string, status: string) {
    super(`file ${file} failed with status ${status}`);
    this.file = file;
    this.status = status;
  }
}

/** The job cannot go on. `lines` go to the job log; `code` is the exit code. */
export class JobStopped extends Error {
  readonly lines: string[];
  readonly code: number;

  constructor(code: number, ...lines: string[]) {
    super(lines.join('\n'));
    this.code = code;
    this.lines = lines;
  }
}

/** An amount field holds something other than digits and a sign. */
export class InvalidAmount extends Error {
  constructor(field: string, bytes: string) {
    super(`INVALID AMOUNT IN ${field}: ${Buffer.from(bytes, 'latin1').toString('hex')}`);
  }
}

/** The input is larger than the old system could handle correctly. */
export class CapacityExceeded extends Error {}
