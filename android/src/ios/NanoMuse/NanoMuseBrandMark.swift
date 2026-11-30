import SwiftUI

/// 登录和首次使用页面展示应用图标，资源由共用矢量母版生成。
struct NanoMuseBrandMark: View {
    var size: CGFloat = 72

    var body: some View {
        Image("StelbyBrandMark")
            .resizable()
            .scaledToFit()
            .frame(width: size, height: size)
            .accessibilityHidden(true)
    }
}
