import { createElement } from "react";
import { act, create, type ReactTestRenderer } from "react-test-renderer";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { api } from "../api";
import { setLocaleSetting } from "../i18n";
import type { ConnectionsData } from "../types";
import { ModelCard } from "./ConnectionsScreen";

const store = vi.hoisted(() => ({
  state: { hub: { account: { signed_in: false, any_model: false } } },
  toast: vi.fn(), setTab: vi.fn(),
}));
vi.mock("../store", () => ({ useStore: () => store }));

// 模拟已缓存的官方选项；退出登录后，旧列表仍存在也不能重新选择或保存。
const data = {
  providers: {
    nanomuse_cloud: { cloud: true, label: "Legacy provider label", group: "cloud", provider: "openai", base_url: "https://relay.example.com/v1", models: ["sample"], key_optional: true },
    deepseek: { label: "Own provider", group: "openai", provider: "openai", base_url: "https://api.deepseek.com/v1", models: ["sample"] },
  },
  endpoints: [],
  llm: { provider: "openai", base_url: "https://relay.example.com/v1", model: "sample", tool_mode: "auto", key_source: "none", cloud: true },
  gui: { enabled: false, model: "", endpoint: "", effective_model: "" },
} as unknown as ConnectionsData;
let screen: ReactTestRenderer;

beforeEach(() => {
  setLocaleSetting("en");
  store.state.hub.account.signed_in = false;
  store.toast.mockClear();
  vi.spyOn(api, "llmModels").mockResolvedValue({ models: ["sample"], source: "live" });
  vi.spyOn(api, "cloudUseAsModel").mockResolvedValue({});
});
afterEach(() => {
  if (screen) act(() => screen.unmount());
  vi.restoreAllMocks();
});

describe("official model source requires sign-in", () => {
  it("disables the cached official choice and save, and never loads its model menu", async () => {
    await act(async () => { screen = create(createElement(ModelCard, { data, compact: true, onChange: () => {} })); });
    expect(screen.root.findByProps({ "data-testid": "model-source-nanomuse_cloud" }).props.disabled).toBe(true);
    expect(screen.root.findByProps({ "data-testid": "model-source-save" }).props.disabled).toBe(true);
    expect(screen.root.findByProps({ "data-testid": "model-source-deepseek" }).props.disabled).toBe(false);
    await act(async () => { await screen.root.findByProps({ "data-testid": "model-source-save" }).props.onClick(); });
    expect(api.cloudUseAsModel).not.toHaveBeenCalled();
    expect(api.llmModels).not.toHaveBeenCalled();
    expect(store.toast).toHaveBeenCalledWith("Sign in to select the official model source.");
  });

  it("allows the official choice after sign-in", async () => {
    store.state.hub.account.signed_in = true;
    await act(async () => { screen = create(createElement(ModelCard, { data, compact: true, onChange: () => {} })); });
    expect(screen.root.findByProps({ "data-testid": "model-source-nanomuse_cloud" }).props.disabled).toBe(false);
    expect(screen.root.findByProps({ "data-testid": "model-source-save" }).props.disabled).toBe(false);
  });
});
