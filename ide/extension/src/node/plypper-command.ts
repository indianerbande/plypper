import { existsSync } from 'node:fs';
import { resolve } from 'node:path';

export function plypperCommand(...args: string[]): { command: string; args: string[] } {
    // The compiled backend lives in ide/lib/backend in a checkout.
    const python = process.env.PLYPPER_PYTHON;
    const checkout = resolve(__dirname, '../../..');
    if (existsSync(resolve(checkout, 'plypper/__main__.py'))) {
        const runCheckout = [
            'import sys',
            'from runpy import run_module',
            'sys.path.insert(0, sys.argv.pop(1))',
            'run_module("plypper", run_name="__main__", alter_sys=True)',
        ].join('\n');
        return {
            command: python || (process.platform === 'win32' ? 'python' : 'python3'),
            args: ['-B', '-c', runCheckout, checkout, ...args],
        };
    }
    // In the Windows distribution, the backend lives in resources/app/lib/backend.
    const bundledPython = resolve(__dirname, '../../../python/python.exe');
    if (process.platform === 'win32' && existsSync(bundledPython)) {
        return { command: bundledPython, args: ['-B', '-m', 'plypper', ...args] };
    }
    return python ? { command: python, args: ['-m', 'plypper', ...args] } : { command: 'plypper', args };
}
