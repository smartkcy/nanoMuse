import Foundation

/// 为共享文件和私有配置选择稳定的持久化目录，兼容重签名缺少 App Group 的安装。
enum NanoMuseStorage {
    nonisolated static let appGroupContainer: URL? = FileManager.default.containerURL(
        forSecurityApplicationGroupIdentifier: SharedContainerStore.appGroupID
    )

    // 一个进程内固定存储位置，避免不同调用方分别回退到不同目录。
    nonisolated static let containerRoot: URL = {
        let support = FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask).first
            ?? URL(fileURLWithPath: NSHomeDirectory(), isDirectory: true)
                .appendingPathComponent("Library/Application Support", isDirectory: true)
        return resolveContainer(appGroup: appGroupContainer, applicationSupport: support)
    }()

    /// 同时具备共享目录和文件扩展时，才注册系统文件提供器。
    nonisolated static let fileProviderAvailable: Bool = {
        guard appGroupContainer != nil, let plugins = Bundle.main.builtInPlugInsURL else { return false }
        return FileManager.default.fileExists(
            atPath: plugins.appendingPathComponent("MinisFileProvider.appex", isDirectory: true).path
        )
    }()

    /// 原共享目录可用时保持旧路径；权限缺失时在 Application Support 中保存应用数据。
    nonisolated static func resolveContainer(appGroup: URL?, applicationSupport: URL) -> URL {
        appGroup ?? applicationSupport.appendingPathComponent("Minis", isDirectory: true)
    }
}
