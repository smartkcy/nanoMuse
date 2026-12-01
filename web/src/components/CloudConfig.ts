import { useEffect, useState } from "react";
import { api } from "../api";
import type { CloudConfig } from "../types";

let cached: CloudConfig | null = null;
let pending: Promise<CloudConfig> | null = null;
/** 账号页面共享中继配置查询，不依赖已经移除的推广组件。 */
export function useCloudConfig(): CloudConfig {
  const [cfg, setCfg] = useState<CloudConfig>(cached ?? {});
  useEffect(() => {
    if (cached) return;
    pending ??= api
      .cloudConfig()
      .then((c) => (cached = c && typeof c === "object" ? c : {}))
      .catch(() => (cached = {}));
    let live = true;
    pending.then((c) => live && setCfg(c));
    return () => {
      live = false;
    };
  }, []);
  return cfg;
}
