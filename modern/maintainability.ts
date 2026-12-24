/**
 * Measures the new code: length of every function, and state shared through module scope.
 * usage: node maintainability.ts [SOURCE_FOLDER]   prints JSON
 */
import { readFileSync, readdirSync } from 'node:fs';
import { join, relative } from 'node:path';
import { SyntaxKind, type Node, type SourceFile } from 'typescript/ast';
import { API } from 'typescript/sync';

const CHANGES_ITS_OBJECT = new Set([
  'push', 'pop', 'shift', 'unshift', 'splice', 'sort', 'reverse', 'fill', 'set', 'add', 'delete', 'clear',
]);
const FUNCTION_KINDS = new Set([
  SyntaxKind.FunctionDeclaration, SyntaxKind.FunctionExpression, SyntaxKind.ArrowFunction,
  SyntaxKind.MethodDeclaration, SyntaxKind.Constructor, SyntaxKind.GetAccessor, SyntaxKind.SetAccessor,
]);

interface FunctionLength { readonly file: string; readonly line: number; readonly name: string; readonly lines: number }

function* everyNode(node: Node): Generator<Node> {
  yield node;
  const children: Node[] = [];
  node.forEachChild((child) => { children.push(child); return undefined; });
  for (const child of children) yield* everyNode(child);
}

const lineAt = (file: SourceFile, position: number) => file.getLineAndCharacterOfPosition(position).line + 1;

function functionsIn(file: SourceFile, name: string): FunctionLength[] {
  return [...everyNode(file)].filter((node) => FUNCTION_KINDS.has(node.kind)).map((node) => {
    const first = lineAt(file, node.getStart(file));
    const label = (node as { name?: Node }).name?.getText(file) ?? '(anonymous)';
    return { file: name, line: first, name: label, lines: lineAt(file, node.end) - first + 1 };
  });
}

/** Names declared at the top of a module, and which of them can be reassigned. */
function moduleVariables(file: SourceFile): { name: string; reassignable: boolean }[] {
  return file.statements.filter((s) => s.kind === SyntaxKind.VariableStatement).flatMap((statement) => {
    const reassignable = !/^(export\s+)?const\b/.test(statement.getText(file));
    return [...everyNode(statement)]
      .filter((n) => n.kind === SyntaxKind.VariableDeclaration && n.parent.parent === statement)
      .map((n) => ({ name: (n as unknown as { name: Node }).name.getText(file), reassignable }));
  });
}

/** The variable at the start of `a.b[c].d`. */
function rootName(node: Node, file: SourceFile): string {
  return /^[\w$]+/.exec(node.getText(file))?.[0] ?? '';
}

/** Module-level variables that are reassigned, or whose object is changed, anywhere in the file. */
function sharedStateIn(file: SourceFile, name: string): string[] {
  const variables = moduleVariables(file);
  const known = new Set(variables.map((v) => v.name));
  const found = variables.filter((v) => v.reassignable).map((v) => `${name}: ${v.name} can be reassigned`);
  for (const node of everyNode(file)) {
    const parts = node as unknown as { left?: Node; operatorToken?: Node; expression?: Node; modifiers?: Node[] };
    if (node.kind === SyntaxKind.BinaryExpression && /^([-+*/%&|^?]+|<<|>>>?)?=$/.test(parts.operatorToken!.getText(file))
      && known.has(rootName(parts.left!, file))) found.push(`${name}: ${node.getText(file).slice(0, 60)}`);
    if (node.kind === SyntaxKind.CallExpression) {
      const [, root, method] = /^([\w$]+)[\s\S]*\.(\w+)$/.exec(parts.expression!.getText(file)) ?? [];
      const direct = root !== undefined && parts.expression!.getText(file) === `${root}.${method}`;
      if (direct && known.has(root) && CHANGES_ITS_OBJECT.has(method!)) found.push(`${name}: ${node.getText(file).slice(0, 60)}`);
    }
    if (node.kind === SyntaxKind.PropertyDeclaration && /^(\w+ )*static (?!.*readonly)/.test(node.getText(file))) {
      found.push(`${name}: ${node.getText(file).slice(0, 60)}`);
    }
  }
  return found;
}

const folder = process.argv[2] ?? join(import.meta.dirname, 'src');
const api = new API();
const files = readdirSync(folder, { recursive: true, encoding: 'utf8' }).filter((f) => f.endsWith('.ts')).sort();
const parsed = files.map((name) => {
  const path = join(folder, name);
  return { name: relative('.', name).replaceAll('\\', '/'), file: api.createSourceFile(path, readFileSync(path, 'utf8')).sourceFile };
});
const functions = parsed.flatMap(({ name, file }) => functionsIn(file, name)).sort((a, b) => b.lines - a.lines);
const sharedState = parsed.flatMap(({ name, file }) => sharedStateIn(file, name));
console.log(JSON.stringify({ files: files.length, functions: functions.length, longest: functions.slice(0, 5), sharedState }, null, 2));
api.close();
