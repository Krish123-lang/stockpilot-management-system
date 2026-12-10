import path from "path";

import { expect, test } from "@playwright/test";

const OUT = path.resolve(process.cwd(), "../docs/screenshots");

async function login(page: import("@playwright/test").Page) {
  await page.goto("/login");
  await page.getByLabel("Email").fill("demo@example.com");
  await page.getByLabel("Password").fill("Str0ngPass!123");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByRole("heading", { name: "Dashboard" })).toBeVisible();
}

test("capture portfolio screenshots", async ({ page }) => {
  await login(page);

  const pages = [
    ["dashboard", "/", "Dashboard"],
    ["products", "/products", "Products"],
    ["inventory", "/inventory", "Inventory"],
    ["stock-monitoring", "/stock-monitoring", "Stock Monitoring"],
    ["goods-receiving", "/goods-receiving", "Goods Receiving"],
    ["reports", "/reports", "Reports"],
  ] as const;

  for (const [name, route, heading] of pages) {
    await page.goto(route);
    await expect(page.getByRole("heading", { name: heading, exact: true }).first()).toBeVisible();
    await page.waitForTimeout(400);
    await page.screenshot({ path: path.join(OUT, `${name}.png`), fullPage: true });
  }
});
