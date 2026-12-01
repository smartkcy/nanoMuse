import XCTest
@testable import Minis

@MainActor
final class NanoMuseStorageTests: XCTestCase {
    /// 重签名缺少 App Group 时，仍使用持久化的应用目录。
    func testMissingAppGroupUsesApplicationSupport() {
        let support = FileManager.default.temporaryDirectory
            .appendingPathComponent("storage-test", isDirectory: true)
        let root = NanoMuseStorage.resolveContainer(appGroup: nil, applicationSupport: support)

        XCTAssertEqual(root, support.appendingPathComponent("Minis", isDirectory: true))
    }

    /// 已授权的共享目录保持原路径，避免已有文件因升级而不可见。
    func testAuthorizedAppGroupKeepsExistingContainer() {
        let support = FileManager.default.temporaryDirectory.appendingPathComponent("support")
        let shared = FileManager.default.temporaryDirectory.appendingPathComponent("shared")

        XCTAssertEqual(
            NanoMuseStorage.resolveContainer(appGroup: shared, applicationSupport: support),
            shared
        )
    }

    /// 沙箱模式下重新解析目录后，仍能读取上次保存的角色与配置文件。
    func testFallbackFilesSurviveResolvingTheContainerAgain() throws {
        let fm = FileManager.default
        let support = fm.temporaryDirectory.appendingPathComponent(UUID().uuidString, isDirectory: true)
        defer { try? fm.removeItem(at: support) }

        let root = NanoMuseStorage.resolveContainer(appGroup: nil, applicationSupport: support)
        let memory = root.appendingPathComponent("MinisFileProvider/memory", isDirectory: true)
        let config = root.appendingPathComponent("MinisConfig", isDirectory: true)
        try fm.createDirectory(at: memory, withIntermediateDirectories: true)
        try fm.createDirectory(at: config, withIntermediateDirectories: true)
        try "saved soul".write(to: memory.appendingPathComponent("SOUL.md"), atomically: true, encoding: .utf8)
        try "{}".write(to: config.appendingPathComponent("servers.json"), atomically: true, encoding: .utf8)

        let reopened = NanoMuseStorage.resolveContainer(appGroup: nil, applicationSupport: support)
        XCTAssertEqual(try String(contentsOf: reopened.appendingPathComponent("MinisFileProvider/memory/SOUL.md"), encoding: .utf8), "saved soul")
        XCTAssertEqual(try String(contentsOf: reopened.appendingPathComponent("MinisConfig/servers.json"), encoding: .utf8), "{}")
    }

    /// 覆盖日志中的真实启动入口以及配置目录读取，不只检查路径字符串。
    func testStartupSoulCacheAndConfigUseTheResolvedContainer() {
        SoulStore.refreshCache()
        XCTAssertEqual(
            AIChatViewModel.minisMemoryPersistentDir,
            NanoMuseStorage.containerRoot.appendingPathComponent("MinisFileProvider/memory", isDirectory: true)
        )
        XCTAssertEqual(
            AIChatViewModel.minisConfigRoot,
            NanoMuseStorage.containerRoot.appendingPathComponent("MinisConfig", isDirectory: true)
        )
    }
}
