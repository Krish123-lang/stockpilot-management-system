import { beforeEach, describe, expect, it, vi } from "vitest";

import { apiClient } from "../lib/apiClient";
import { getReadiness } from "./health";

vi.mock("../lib/apiClient", () => ({
  apiClient: { get: vi.fn() },
}));

describe("health service", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("returns the readiness payload from the real endpoint contract", async () => {
    vi.mocked(apiClient.get).mockResolvedValue({ data: { status: "ready" } });
    await expect(getReadiness()).resolves.toEqual({ status: "ready" });
    expect(apiClient.get).toHaveBeenCalledWith("/health/ready");
  });
});
