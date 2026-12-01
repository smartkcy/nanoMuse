import { cx } from "../util";

/**
 * 显示阿备的应用图标；与各原生端共用用户确认的 PNG 母图。
 * 登录入口和连接等待页使用应用标识，个人助手头像仍由用户自行设置。
 */
export function BrandMark({ size = 72, className }: { size?: number; className?: string }) {
  return <img src="/icon.svg" alt="阿备 · abei" width={size} height={size} draggable={false} className={cx("block shrink-0 select-none", className)} style={{ width: size, height: size }} />;
}
