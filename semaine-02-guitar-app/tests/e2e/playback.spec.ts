import { expect, test } from "@playwright/test";

test("Lire ouvre le lecteur visible sur la page Accords", async ({ page }) => {
  await page.goto("/");

  const playButton = page.getByRole("button", { name: "Lire" }).first();
  await playButton.scrollIntoViewIfNeeded();
  await playButton.click();

  await expect(page).toHaveURL(/\/chords$/);
  const playerTitle = page.getByRole("heading", { level: 2, name: /^Lecture —/ });
  await expect(playerTitle).toBeInViewport();
  await expect(page.getByRole("button", { name: "Lecture", exact: true })).toBeVisible();
});

test("Le réglage Temps / accord est conservé après rechargement", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Lire" }).first().click();
  await expect(page).toHaveURL(/\/chords$/);

  const beats = page.getByRole("spinbutton", { name: "Temps / accord" });
  await beats.fill("6");
  await beats.press("Enter");

  await page.reload();
  await expect(page.getByRole("spinbutton", { name: "Temps / accord" })).toHaveValue("6");
});
