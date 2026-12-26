import { chromium } from "/home/zoro/Roger/Projects/All-Stack/Agriculture/harvestpredict/frontend/node_modules/playwright/index.mjs";

const executablePath = process.env.PLAYWRIGHT_CHROMIUM_PATH || "/usr/bin/chromium";
const browser = await chromium.launch({ executablePath, headless: true, args: ["--disable-gpu"] });
const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });

const consoleErrors = [];
const pageErrors = [];
page.on("console", (m) => { if (m.type() === "error") consoleErrors.push(m.text()); });
page.on("pageerror", (e) => pageErrors.push(e.message));

await page.goto("http://127.0.0.1:5101", { waitUntil: "networkidle" });
await page.getByRole("button", { name: "Fill Seed Demo" }).click();
await page.getByRole("button", { name: "Sign in" }).click();
await page.getByRole("button", { name: "Sign out" }).waitFor();
await page.getByText("North Valley Cooperative").first().waitFor();

// Add a new field polygon via UI
await page.getByLabel("Field Name").fill("East Audit Parcel");
await page.getByRole("button", { name: "Add Field Polygon" }).click();
await page.getByText(/East Audit Parcel/).first().waitFor();

// Reload and verify PostgreSQL persistence
await page.reload({ waitUntil: "networkidle" });
await page.getByText(/East Audit Parcel/).first().waitFor();

// Switch across tabs and test offline queue + sync
await page.getByRole("tab", { name: "Crop Calendar" }).click();
await page.getByText("Crop Calendar & Growth Stages").waitFor();

await page.getByRole("tab", { name: "Inputs & Tasks" }).click();
await page.getByRole("button", { name: "Online Mode" }).click();
await page.getByRole("button", { name: "Queue Done" }).first().click();
await page.getByRole("button", { name: /Sync 1 Queued/ }).click();
await page.getByText(/Synced 1 mutations/).waitFor();

await page.getByRole("tab", { name: "Finance & Harvests" }).click();
await page.getByText("Field Profitability Breakdown").waitFor();
await page.screenshot({ path: "../test-results/farmos-desktop.png", fullPage: true });

await page.setViewportSize({ width: 768, height: 1024 });
if (await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth)) {
  throw new Error("Tablet overflow detected");
}
await page.setViewportSize({ width: 375, height: 812 });
await page.screenshot({ path: "../test-results/farmos-mobile.png", fullPage: true });
if (await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth)) {
  throw new Error("Mobile overflow detected");
}

await browser.close();
if (pageErrors.length > 0) throw new Error(`Page errors: ${pageErrors.join("; ")}`);
if (consoleErrors.length > 0) throw new Error(`Console errors: ${consoleErrors.join("; ")}`);
console.log("FarmOS E2E PASSED");
