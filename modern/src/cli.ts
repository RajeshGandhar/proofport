/**
 * node src/cli.ts run PROGRAM FOLDER [--parm TEXT] [--now "YYYY-MM-DD-HH.MM.SS.hh0000"]
 * node src/cli.ts night FOLDER [--now ...]
 * Files in FOLDER carry the program's file names (run) or the shared names of nightly.ts (night).
 */
import { parseArgs } from 'node:util';
import { jobs } from './jobs/index.ts';
import { FolderStore } from './lib/folderStore.ts';
import { runJob } from './lib/job.ts';
import { runNight } from './nightly.ts';

function currentTimestamp(): string {
  const [date, time] = new Date().toISOString().split('T') as [string, string];
  return `${date}-${time.slice(0, 11).replaceAll(':', '.')}0000`;
}

function main(args: string[]): number {
  const { positionals, values } = parseArgs({
    args, allowPositionals: true, options: { parm: { type: 'string' }, now: { type: 'string' } },
  });
  const timestamp = values.now ?? currentTimestamp();
  const [command, ...rest] = positionals;

  if (command === 'run' && rest.length === 2 && jobs[rest[0]!]) {
    const store = new FolderStore(rest[1]!);
    const code = runJob(jobs[rest[0]!]!, { store, timestamp, parameter: values.parm ?? '', log: console.log });
    store.save();
    return code;
  }
  if (command === 'night' && rest.length === 1) {
    const store = new FolderStore(rest[0]!);
    const results = runNight({ store, timestamp });
    store.save();
    results.forEach(({ program, code }) => console.log(`${program} ended with code ${code}`));
    return Math.max(...results.map(({ code }) => code));
  }
  console.error('usage: cli.ts run PROGRAM FOLDER [--parm TEXT] | cli.ts night FOLDER   [--now TIMESTAMP]');
  return 2;
}

process.exitCode = main(process.argv.slice(2));
