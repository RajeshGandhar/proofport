import type { Statement } from './createStatements.ts';

const FULL_WIDTH = (style: string) => `<td colspan="3" style="padding:0px 5px;background-color:${style};">`;
const COLUMN = (width: number, color: string, align: string) =>
  `<td style="width:${width}%; padding:0px 5px; background-color:${color}; text-align:${align};">`;
const LARGE = (value: string) => `<p style="font-size:16px">${value}</p>`;
const TITLE_STYLE = '#33FFD1; text-align:center';

const row = (...cells: string[][]) => ['<tr>', ...cells.flatMap((cell) => [...cell, '</td>']), '</tr>'];

/** Trailing blanks go, but two are put back: the old report cut at the first double space. */
const trimmed = (value: string) => `${value.split('  ', 1)[0]}  `;
/** The old report also cut these values at an asterisk. */
const upToStar = (value: string) => value.split('*', 1)[0];

export function startOfStatement({ accountId, name, address, balance, creditScore }: Statement): string[] {
  return [
    '<!DOCTYPE html>', '<html lang="en">', '<head>', '<meta charset="utf-8">',
    '<title>HTML Table Layout</title>', '</head>', '<body style="margin:0px;">',
    '<table  align="center" frame="box" style="width:70%; font:12px Segoe UI,sans-serif;">',
    ...row([FULL_WIDTH('#1d1d96b3'), `<h3>Statement for Account Number: ${accountId}</h3>`]),
    ...row([
      FULL_WIDTH('#FFAF33'), LARGE('Bank of XYZ'), '<p>410 Terry Ave N</p>', '<p>Seattle WA 99999</p>',
    ]),
    ...row([
      FULL_WIDTH('#f2f2f2'), LARGE(trimmed(name.slice(0, 50))),
      ...address.map((line) => `<p>${trimmed(line)}</p>`),
    ]),
    ...row([FULL_WIDTH(TITLE_STYLE), LARGE('Basic Details')]),
    ...row([
      FULL_WIDTH('#f2f2f2'),
      `<p>Account ID         : ${upToStar(accountId)}</p>`,
      `<p>Current Balance    : ${balance}</p>`,
      `<p>FICO Score         : ${upToStar(creditScore)}</p>`,
    ]),
    ...row([FULL_WIDTH(TITLE_STYLE), LARGE('Transaction Summary')]),
    ...row(
      [COLUMN(25, '#33FF5E', 'left'), LARGE('Tran ID')],
      [COLUMN(55, '#33FF5E', 'left'), LARGE('Tran Details')],
      [COLUMN(20, '#33FF5E', 'right'), LARGE('Amount')],
    ),
  ];
}

export function transactionRow(id: string, details: string, amount: string): string[] {
  return row(
    [COLUMN(25, '#f2f2f2', 'left'), `<p>${upToStar(id)}</p>`],
    [COLUMN(55, '#f2f2f2', 'left'), `<p>${upToStar(details)}</p>`],
    [COLUMN(20, '#f2f2f2', 'right'), `<p>${amount}</p>`],
  );
}

export function endOfStatement(): string[] {
  return [
    ...row([FULL_WIDTH('#1d1d96b3'), '<h3>End of Statement</h3>']),
    '</table>', '</body>', '</html>',
  ];
}
