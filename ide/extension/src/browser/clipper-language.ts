import type { FrontendApplicationContribution } from '@theia/core/lib/browser/frontend-application-contribution.js';
import { injectable } from '@theia/core/shared/inversify/index.js';
import { languages } from '@theia/monaco-editor-core';

const clipperLanguage: languages.IMonarchLanguage = {
    defaultToken: '',
    ignoreCase: true,
    keywords: [
        'begin', 'break', 'case', 'do', 'else', 'elseif', 'end', 'endcase', 'enddo', 'endif',
        'exit', 'for', 'if', 'loop', 'next', 'otherwise', 'recover', 'return', 'sequence', 'step', 'to', 'while', 'with',
        'external', 'field', 'function', 'init', 'local', 'memvar', 'parameters', 'private',
        'procedure', 'public', 'release', 'request', 'static',
        'class', 'create', 'endclass', 'export', 'exported', 'from', 'hidden', 'inherit', 'metaclass',
        'method', 'protected', 'readonly', 'ro', 'self', 'shared', 'super', 'var',
        'append', 'blank', 'close', 'commit', 'continue', 'delete', 'find', 'go', 'goto', 'index',
        'locate', 'pack', 'recall', 'reindex', 'replace', 'seek', 'select', 'set', 'skip', 'unlock', 'use', 'zap',
        'box', 'clear', 'cls', 'color', 'get', 'keyboard', 'menu', 'message', 'picture', 'prompt',
        'read', 'save', 'say', 'valid', 'wait', 'when',
    ],
    tokenizer: {
        root: [
            [/^[ \t]*\*.*/, 'comment'],
            [/\/\/.*|&&.*/, 'comment'],
            [/\/\*/, 'comment', '@blockComment'],
            [/^([ \t]*#[ \t]*include\b)([ \t]+)(<[^>]*>)/, ['keyword.directive', 'white', 'string']],
            [/^[ \t]*#[ \t]*(?:define|undef|include|ifdef|ifndef|if|elif|else|endif|x?command|x?translate|error|stdout|pragma|line)\b/,
                'keyword.directive'],
            [/"[^"]*"|'[^']*'/, 'string'],
            [/"[^\r\n]*|'[^\r\n]*/, 'string.invalid'],
            [/\.[tf]\.|\bnil\b/, 'constant.language'],
            [/\.(?:and|or|not)\./, 'operator'],
            [/[0-9]*\.[0-9]+|[0-9]+/, 'number'],
            [/^[ \t]*@/, 'keyword'],
            [/^([ \t]*(?:(?:static|init|exit)[ \t]+)?(?:procedure|function|method|create[ \t]+class))([ \t]+)([a-z_][a-z0-9_]*)/,
                ['keyword', 'white', 'identifier']],
            [/(::?|->)([a-z_][a-z0-9_]*)/, ['operator', 'identifier']],
            [/[a-z_][a-z0-9_]*/, { cases: { '@keywords': 'keyword', '@default': 'identifier' } }],
            [/[{}()[\]]/, '@brackets'],
            [/[+*/%^!=<>$?@&|\\-]+|:=/, 'operator'],
            [/[,:;.#]/, 'delimiter'],
        ],
        blockComment: [
            [/[^*]+/, 'comment'],
            [/\*\//, 'comment', '@pop'],
            [/\*/, 'comment'],
        ],
    },
};

@injectable()
export class ClipperLanguageContribution implements FrontendApplicationContribution {
    initialize(): void {
        const id = 'clipper';
        languages.register({ id, aliases: ['Clipper', 'clipper'], extensions: ['.prg', '.prc', '.ch'] });
        languages.setMonarchTokensProvider(id, clipperLanguage);
        languages.setLanguageConfiguration(id, {
            comments: { lineComment: '//', blockComment: ['/*', '*/'] },
            brackets: [['(', ')'], ['[', ']'], ['{', '}']],
        });
    }
}
