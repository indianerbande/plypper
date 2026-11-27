import { ConnectionHandler, RpcConnectionHandler } from '@theia/core/lib/common/messaging/index.js';
import { EncodingService } from '@theia/core/lib/common/encoding-service.js';
import { ContainerModule } from '@theia/core/shared/inversify/index.js';
import { DebugAdapterContribution } from '@theia/debug/lib/common/debug-model.js';
import { Cp437EncodingService } from '../common/cp437-encoding-service.js';
import { PlypperToolchainClient, plypperToolchainPath } from '../common/plypper-toolchain.js';
import { PlypperToolchainServer } from './plypper-toolchain-server.js';
import { PlypperDebugAdapter } from './plypper-debug-adapter.js';

export default new ContainerModule((bind, _unbind, _isBound, rebind) => {
    rebind(EncodingService).to(Cp437EncodingService).inSingletonScope();
    bind(DebugAdapterContribution).to(PlypperDebugAdapter).inSingletonScope();
    bind(ConnectionHandler).toDynamicValue(() =>
        new RpcConnectionHandler<PlypperToolchainClient>(plypperToolchainPath, client => {
            const server = new PlypperToolchainServer(client);
            client.onDidCloseConnection(() => { void server.stop(); });
            return server;
        }),
    ).inSingletonScope();
});
