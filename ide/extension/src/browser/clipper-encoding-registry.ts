import { EncodingRegistry } from '@theia/core/lib/browser/encoding-registry.js';
import { URI } from '@theia/core/lib/common/uri.js';
import { injectable } from '@theia/core/shared/inversify/index.js';
import { clipperEncoding } from '../common/cp437-encoding-service.js';

@injectable()
export class ClipperEncodingRegistry extends EncodingRegistry {
    protected override getEncodingOverride(resource: URI): string | undefined {
        if (resource.scheme === 'file' && /^\.(?:prg|prc|ch|clp)$/i.test(resource.path.ext)) {
            return clipperEncoding;
        }
        return super.getEncodingOverride(resource);
    }
}
