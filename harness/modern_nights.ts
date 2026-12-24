/**
 * Runs the new nightly job over many days in one folder.
 * usage: node modern_nights.ts SOURCE_FOLDER WORK_FOLDER
 * WORK_FOLDER/days.json lists [{ day, timestamp }]; WORK_FOLDER/in/<day> holds that day's input files;
 * the state after each day is copied to WORK_FOLDER/out/<day>, with the job logs.
 */
import { cpSync, readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [source, work] = process.argv.slice(2) as [string, string];
const load = (file: string) => import(pathToFileURL(resolve(source, file)).href);
const { runNight } = await load('nightly.ts');
const { FolderStore } = await load('lib/folderStore.ts');

const shared = join(work, 'shared');
for (const { day, timestamp } of JSON.parse(readFileSync(join(work, 'days.json'), 'utf8'))) {
  cpSync(join(work, 'in', day), shared, { recursive: true });
  const store = new FolderStore(shared);
  const results = runNight({ store, timestamp });
  store.save();
  cpSync(shared, join(work, 'out', day), { recursive: true });
  for (const { program, code, log } of results) {
    const text = `${log.map((line: string) => `${line}\n`).join('')}CODE ${code}\n`;
    writeFileSync(join(work, 'out', day, `${program}.log`), text, 'latin1');
  }
}
