import { BinaryBuffer, BinaryBufferReadable } from '@theia/core/lib/common/buffer.js';
import { EncodingService, ResourceEncoding } from '@theia/core/lib/common/encoding-service.js';
import { Readable } from '@theia/core/lib/common/stream.js';
import { injectable } from '@theia/core/shared/inversify/index.js';

export const clipperEncoding = 'cp437';

@injectable()
export class Cp437EncodingService extends EncodingService {
    override encode(value: string, options?: ResourceEncoding): BinaryBuffer {
        const encoded = super.encode(value, options);
        if (options?.encoding === clipperEncoding && this.decode(encoded, clipperEncoding) !== value) {
            throw new Error('This file contains characters that cannot be saved in CP437.');
        }
        return encoded;
    }

    override encodeStream(value: string | Readable<string>, options?: ResourceEncoding): Promise<BinaryBuffer | BinaryBufferReadable>;
    override encodeStream(value?: string | Readable<string>, options?: ResourceEncoding): Promise<BinaryBuffer | BinaryBufferReadable | undefined>;
    override async encodeStream(value?: string | Readable<string>, options?: ResourceEncoding): Promise<BinaryBuffer | BinaryBufferReadable | undefined> {
        if (options?.encoding === clipperEncoding && value !== undefined) {
            const text = typeof value === 'string' ? value : Readable.toString(value);
            return this.encode(text, options);
        }
        return super.encodeStream(value, options);
    }
}
