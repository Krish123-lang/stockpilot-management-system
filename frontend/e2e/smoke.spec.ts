import { expect, test } from "@playwright/test";

test("login, session restore and authenticated navigation", async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel("Email").fill("demo@example.com");
  await page.getByLabel("Password").fill("Str0ngPass!123");
  await page.getByRole("button", { name: "Sign in" }).click();

  await expect(page.getByRole("heading", { name: "Dashboard" })).toBeVisible();

  // The refresh cookie should restore the session without another login.
  await page.reload();
  await expect(page.getByRole("heading", { name: "Dashboard" })).toBeVisible();

  await page.getByRole("link", { name: "Products" }).click();
  await expect(page.getByRole("heading", { name: "Products" })).toBeVisible();

  await page.getByRole("link", { name: "Notifications" }).click();
  await expect(page.getByRole("heading", { name: "Notifications" })).toBeVisible();
});

async function login(page: import("@playwright/test").Page) {
  await page.goto("/login");
  await page.getByLabel("Email").fill("demo@example.com");
  await page.getByLabel("Password").fill("Str0ngPass!123");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByRole("heading", { name: "Dashboard" })).toBeVisible();
}

test("create a product with a variant", async ({ page }) => {
  await login(page);
  await page.getByRole("link", { name: "Products" }).click();
  const name = `E2E Product ${Date.now()}`;
  await page.getByPlaceholder("Product name").fill(name);
  await page.getByPlaceholder("Variant").fill("16GB");
  await page.getByPlaceholder("Cost").fill("100");
  await page.locator("form select").first().selectOption({ index: 1 });
  await page.getByRole("button", { name: "Add product" }).click();
  await expect(page.getByText(name)).toBeVisible();
});

test("create a supplier", async ({ page }) => {
  await login(page);
  await page.getByRole("link", { name: "Suppliers" }).click();
  const supplier = `E2E Supplier ${Date.now()}`;
  await page.getByPlaceholder("Name").fill(supplier);
  await page.getByPlaceholder("Code").fill(`E2E${Date.now().toString().slice(-6)}`);
  await page.getByRole("button", { name: "Add supplier" }).click();
  await expect(page.getByText(supplier)).toBeVisible();
});

test("account menu shows profile and signs out", async ({ page }) => {
  await login(page);
  await page.getByRole("button", { name: "Account menu" }).click();
  await expect(page.getByText("demo@example.com")).toBeVisible();
  await page.getByRole("button", { name: "Sign out" }).click();
  await expect(page).toHaveURL(/\/login/);
});

test("navigate from inventory to movements without a refresh", async ({ page }) => {
  await login(page);
  await page.locator('a[href="/inventory"]').click();
  await expect(page.getByRole("heading", { name: "Inventory", exact: true })).toBeVisible();
  await page.locator('a[href="/inventory/movements"]').click();
  await expect(page.getByRole("heading", { name: "Inventory Movements" })).toBeVisible();
});

test("create a purchase requisition", async ({ page }) => {
  await login(page);
  await page.getByRole("link", { name: "Requisitions" }).click();
  const reason = `E2E restock ${Date.now()}`;
  await page.getByPlaceholder("Justification").fill(reason);
  await page.getByPlaceholder("Quantity").fill("5");
  await page.locator("form select").first().selectOption({ index: 1 });
  await page.locator("form select").nth(1).selectOption({ index: 1 });
  await page.getByRole("button", { name: "Create requisition" }).click();
  await expect(page.getByText(reason)).toBeVisible();
});
