import assert from 'node:assert/strict';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { FolderStore } from '../src/lib/folderStore.ts';
import { MemoryStore } from '../src/lib/memoryStore.ts';

const shape = { recordLength: 3, key: { offset: 0, length: 1 } };

test('a record added by one job is read in key order by the next', () => {
  const store = new MemoryStore();
  store.put('F', 'b-1d-1', 3, shape.key);
  store.open('F', 'update', shape).write('a-2');
  assert.equal(store.open('F', 'input', shape).readNext(), 'a-2');
});

test('a second record with the same key is refused with status 22', () => {
  const file = new MemoryStore().open('F', 'output', shape);
  file.write('a-1');
  assert.throws(() => file.write('a-2'), { status: '22' });
});

test('a missing file is refused with status 35', () => {
  assert.throws(() => new MemoryStore().open('F', 'input', shape), { status: '35' });
});

test('a folder store writes back only what was opened for change', () => {
  const folder = mkdtempSync(join(tmpdir(), 'proofport-'));
  try {
    writeFileSync(join(folder, 'F'), 'b-1a-1', 'latin1');
    const store = new FolderStore(folder);
    store.open('F', 'input', shape);
    store.save();
    assert.equal(readFileSync(join(folder, 'F'), 'latin1'), 'b-1a-1');
    store.open('F', 'update', shape).write('c-1');
    store.save();
    assert.equal(readFileSync(join(folder, 'F'), 'latin1'), 'a-1b-1c-1');
  } finally {
    rmSync(folder, { recursive: true });
  }
});
