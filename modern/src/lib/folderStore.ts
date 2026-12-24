import { existsSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import type { FileShape, FileStore, OpenFile, OpenMode } from './files.ts';
import { BLOCKED, MemoryStore } from './memoryStore.ts';

/**
 * Files in a folder, one per name, as fixed-length records; keyed files are kept in key order.
 * Each file is read whole when a job first opens it, and written back by `save`.
 */
export class FolderStore implements FileStore {
  readonly #folder: string;
  readonly #memory = new MemoryStore();
  readonly #loaded = new Set<string>();
  readonly #changed = new Set<string>();

  constructor(folder: string) {
    this.#folder = folder;
  }

  open(name: string, mode: OpenMode, shape: FileShape): OpenFile {
    this.#load(name, shape);
    const file = this.#memory.open(name, mode, shape);
    if (mode !== 'input') this.#changed.add(name);
    return file;
  }

  /** Write every file a job has opened for output or update. */
  save(): void {
    for (const name of this.#changed) {
      writeFileSync(join(this.#folder, name), this.#memory.get(name) ?? '', 'latin1');
    }
    this.#changed.clear();
  }

  #load(name: string, shape: FileShape): void {
    const path = join(this.#folder, name);
    if (this.#loaded.has(name) || !existsSync(path)) return;
    this.#loaded.add(name);
    const content = statSync(path).isDirectory() ? BLOCKED : readFileSync(path, 'latin1');
    this.#memory.put(name, content, shape.recordLength, shape.key);
  }
}

/** Gives a job its own names for shared files, the way job control does. */
export class RenamedStore implements FileStore {
  readonly #store: FileStore;
  readonly #names: Readonly<Record<string, string>>;

  constructor(store: FileStore, names: Readonly<Record<string, string>>) {
    this.#store = store;
    this.#names = names;
  }

  open(name: string, mode: OpenMode, shape: FileShape): OpenFile {
    return this.#store.open(this.#names[name] ?? name, mode, shape);
  }
}
