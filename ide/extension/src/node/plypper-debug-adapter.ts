import { existsSync } from 'node:fs';
import { resolve } from 'node:path';
import { FileUri } from '@theia/core/lib/common/file-uri.js';
import { IJSONSchema } from '@theia/core/lib/common/json-schema.js';
import { injectable } from '@theia/core/shared/inversify/index.js';
import { DebugConfiguration } from '@theia/debug/lib/common/debug-configuration.js';
import { DebugAdapterContribution } from '@theia/debug/lib/common/debug-model.js';
import { plypperDebugType, projectFileName } from '../common/plypper-toolchain.js';
import { plypperCommand } from './plypper-command.js';

@injectable()
export class PlypperDebugAdapter implements DebugAdapterContribution {
    readonly type = plypperDebugType;
    readonly label = 'Plypper';
    readonly languages = ['clipper'];

    provideDebugAdapterExecutable(): { command: string; args: string[] } {
        return plypperCommand('debug-adapter');
    }

    getSchemaAttributes(): IJSONSchema[] {
        return [{ properties: {
            project: { type: 'string', description: 'Path to plypper.project.json relative to the project folder.' },
            stopOnEntry: { type: 'boolean', default: false, description: 'Stop at the first executable line.' },
        } }];
    }

    provideDebugConfigurations(workspaceFolderUri?: string): DebugConfiguration[] {
        if (!workspaceFolderUri || !existsSync(resolve(FileUri.fsPath(workspaceFolderUri), projectFileName))) {
            return [];
        }
        return [{ type: this.type, request: 'launch', name: 'Plypper Project', project: projectFileName }];
    }

    resolveDebugConfigurationWithSubstitutedVariables(config: DebugConfiguration, workspaceFolderUri?: string): DebugConfiguration {
        const folder = workspaceFolderUri ? FileUri.fsPath(workspaceFolderUri) : undefined;
        const project = typeof config.project === 'string' ? config.project : projectFileName;
        return { ...config, project: folder ? resolve(folder, project) : project };
    }
}
