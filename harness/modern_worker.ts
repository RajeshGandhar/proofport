/**
 * Runs the new programs over the same case file the COBOL runner reads.
 * usage: node modern_worker.ts SOURCE_FOLDER SPEC CASES RESULTS TIMESTAMP
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';

const [sourceFolder, specPath, casesPath, resultsPath, timestamp] = process.argv.slice(2) as string[];
const load = (file: string) => import(pathToFileURL(resolve(sourceFolder!, file)).href);
const { jobs } = await load('jobs/index.ts');
const { runJob } = await load('lib/job.ts');
const { MemoryStore, BLOCKED } = await load('lib/memoryStore.ts');
const { FileError } = await load('lib/errors.ts');

interface FileSpec { dd: string; direction: string; length: number; key?: { offset: number; length: number } }

const [header, ...fileLines] = readFileSync(specPath!, 'utf8').trim().split('\n');
const program = header!.split(' ')[0]!;
const files: FileSpec[] = fileLines.map((line) => {
  const [dd, direction, organisation, length, module] = line.trim().split(' ') as string[];
  const keyLength = Number(/K(\d+)A?$/.exec(module!)?.[1]);
  const key = organisation === 'idx' ? { offset: 0, length: keyLength } : undefined;
  return { dd: dd!, direction: direction!, length: Number(length), key };
});

const input = readFileSync(casesPath!);
let at = 0;
const number = () => { at += 4; return input.readUInt32LE(at - 4); };
const bytes = (length: number) => { at += length; return input.toString('latin1', at - length, at); };

/** Lets an operation finish, then reports the wanted status for its nth occurrence, if it had succeeded. */
function withFault(store: any, fault: string) {
  const [verb, dd, occurrence, status] = fault.split(' ');
  let seen = 0;
  const after = <T>(operation: string, name: string, result: T): T => {
    const wanted = operation === verb && name === dd && (seen += 1) === Number(occurrence);
    const succeeded = operation !== 'READ' || result !== undefined;
    if (wanted && succeeded) throw new FileError(name, status);
    return result;
  };
  return {
    open(name: string, mode: string, shape: unknown) {
      const file = after('OPEN', name, store.open(name, mode, shape));
      return {
        readNext: () => after('READ', name, file.readNext()),
        readByKey: (key: string, by: unknown) => after('READ', name, file.readByKey(key, by)),
        write: (record: string) => after('WRITE', name, file.write(record)),
        rewrite: (record: string) => after('REWRITE', name, file.rewrite(record)),
        close: () => after('CLOSE', name, file.close()),
      };
    },
  };
}

const out: Buffer[] = [];
const u32 = (value: number) => { const b = Buffer.alloc(4); b.writeInt32LE(value | 0); return b; };
const block = (content: string | undefined) => {
  const body = Buffer.from(content ?? '', 'latin1');
  out.push(Buffer.from([content === undefined ? 0 : 1]), u32(body.length), body);
};

const total = number();
out.push(u32(total));
for (let n = 0; n < total; n++) {
  const parameter = bytes(number());
  const fault = bytes(number());
  const store = new MemoryStore();
  for (const file of files) {
    const state = number();
    const content = bytes(number());
    if (state !== 0) store.put(file.dd, state === 2 ? BLOCKED : content, file.length, file.key);
  }
  const log: string[] = [];
  const code = runJob(jobs[program], {
    store: fault ? withFault(store, fault) : store,
    timestamp, parameter, log: (line: string) => log.push(line + '\n'),
  });
  out.push(u32(code));
  block(log.join(''));
  for (const file of files) if (file.direction !== 'in') block(store.get(file.dd));
  block(undefined);
}
writeFileSync(resultsPath!, Buffer.concat(out));
