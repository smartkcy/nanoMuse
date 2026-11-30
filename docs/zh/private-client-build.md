# 私人服务器客户端构建

`.github/workflows/private-client-build.yml` 从同一份源码构建 Windows 安装程序和未签名的 iPhone IPA。默认 HTTPS 中继取自仓库 Actions 变量 `NANOMUSE_PRIVATE_RELAY`，安装包不包含账号密码或模型 API Key。

变量填写服务地址，例如 `https://relay.example.com`。准备脚本拒绝 HTTP、认证信息、路径和查询参数，先检查源码配置位置，再仅对构建工作区进行替换；每个平台的构建清单记录源码提交和修改文件哈希。

工作流先检查原始插件和桌面外壳，再注入服务器配置、重新构建插件，打包 Windows runtime 和安装程序。私人版本关闭官方 Windows 自动更新，避免官方更新覆盖当前配置。

iOS 作业在 macOS 上编译原生依赖，以关闭签名的方式构建真机应用，再将 `Payload/Minis.app` 打包为 IPA。这个 IPA 需要安装者自行签名后才能在 iPhone 运行。工作流不发布 TestFlight，也不包含 Apple 签名凭据。

推送到私人构建分支时构建 Windows。需要构建 iOS 时，手动运行工作流并选择 `platform=all` 或 `platform=ios`，避免 Windows 重试重复执行 iOS 原生依赖编译。

构建产物保留 14 天。原有应用权限审批机制保持启用；私人构建只更换默认中继，不改变系统权限模型。
