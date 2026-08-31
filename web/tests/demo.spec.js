import { expect, test } from "@playwright/test";

const viewports = [
  { name: "desktop", width: 1440, height: 900 },
  { name: "mobile", width: 390, height: 844 },
];

for (const viewport of viewports) {
  test(`${viewport.name}: scene renders and primary controls fit`, async ({ page }) => {
    const runtimeErrors = [];
    page.on("pageerror", (error) => runtimeErrors.push(error.message));
    page.on("console", (message) => {
      if (message.type() === "error") runtimeErrors.push(message.text());
    });
    await page.setViewportSize(viewport);
    await page.goto("/");
    await expect(page.locator("#global-status")).toContainText("M0.5 五层验证通过");
    await expect(page.locator("#scene-title")).toContainText("圆轴通孔");
    await expect(page.locator("#probe-actions button")).toHaveCount(12);

    const canvas = page.locator("#viewport canvas");
    await expect(canvas).toBeVisible();
    const canvasBox = await canvas.boundingBox();
    expect(canvasBox.width).toBeGreaterThan(300);
    expect(canvasBox.height).toBeGreaterThan(300);

    const pixelSignal = await canvas.evaluate((element) => {
      const context = element.getContext("webgl2") || element.getContext("webgl");
      const sampleWidth = Math.min(160, element.width);
      const sampleHeight = Math.min(160, element.height);
      const x = Math.max(0, Math.floor((element.width - sampleWidth) / 2));
      const y = Math.max(0, Math.floor((element.height - sampleHeight) / 2));
      const pixels = new Uint8Array(4 * sampleWidth * sampleHeight);
      context.readPixels(x, y, sampleWidth, sampleHeight, context.RGBA, context.UNSIGNED_BYTE, pixels);
      let min = 255;
      let max = 0;
      for (const value of pixels) {
        min = Math.min(min, value);
        max = Math.max(max, value);
      }
      return max - min;
    });
    expect(pixelSignal).toBeGreaterThan(10);

    const overflow = await page.evaluate(() => ({
      document: document.documentElement.scrollWidth - document.documentElement.clientWidth,
      body: document.body.scrollWidth - document.body.clientWidth,
    }));
    expect(overflow.document).toBeLessThanOrEqual(1);
    expect(overflow.body).toBeLessThanOrEqual(1);

    await page.locator('[data-direction="Tz+"]').click();
    await expect(page.locator("#probe-feedback")).toContainText("允许");
    await page.screenshot({
      path: `../reports/web_${viewport.name}_solid.png`,
      fullPage: true,
    });
    await page.locator('[data-mode="voxel"]').click();
    await expect(page.locator('[data-mode="voxel"]')).toHaveClass(/active/);

    await page.screenshot({
      path: `../reports/web_${viewport.name}_voxel.png`,
      fullPage: true,
    });
    expect(runtimeErrors).toEqual([]);
  });
}

test("scene switch exposes blocked and dynamic validation states", async ({ page }) => {
  await page.setViewportSize({ width: 1365, height: 768 });
  await page.goto("/");
  await page.locator(".scene-button").nth(3).click();
  await expect(page.locator("#scene-title")).toContainText("方形直线导向");
  await expect(page.locator("#validation-layers")).toContainText("Tx");
  await page.locator('[data-direction="Ty+"]').click();
  await expect(page.locator("#probe-feedback")).toContainText("受限");
});

test("all exported scenes are reachable with their verified DOF", async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 800 });
  await page.goto("/");
  const expectedDof = ["2", "1", "1", "1", "0"];
  for (let index = 0; index < expectedDof.length; index += 1) {
    await page.locator(".scene-button").nth(index).click();
    await expect(page.locator("#dof-count")).toHaveText(expectedDof[index]);
    await expect(page.locator("#scene-pass")).toHaveText("多层一致");
  }
});
