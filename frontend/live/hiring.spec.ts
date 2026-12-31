import { readFile } from "node:fs/promises"
import { resolve } from "node:path"
import { expect, test, type Page } from "@playwright/test"

const role = "Technical Writer"
const pdf = resolve("../backend/sample_data/alex-morgan.pdf")

async function signIn(page: Page, account: string, dashboard: string) {
  await page.goto("/login")
  await page.getByLabel("Email", { exact: true }).fill(account + "@example.com")
  await page.getByLabel("Password", { exact: true }).fill("password123")
  await page.getByRole("button", { name: "Sign In", exact: true }).click()
  await expect(page.getByRole("heading", { name: dashboard })).toBeVisible()
}

async function signOut(page: Page) {
  await page.getByRole("button", { name: "Sign out" }).click()
  await expect(page.getByRole("link", { name: "Sign in", exact: true })).toBeVisible()
  await page.reload()
  await expect(page.getByRole("link", { name: "Sign in", exact: true })).toBeVisible()
  await page.goto("/dashboard")
  await expect(page).toHaveURL("/login")
}

test("a candidate submits a résumé and sees the employer’s shortlist decision", async ({ page: candidate, browser }) => {
  // A separate context keeps cookies and cross-tab sign-in events independent.
  const employer = await browser.newPage()
  try {
    await test.step("Save a new job and restore the candidate session", async () => {
      await signIn(candidate, "candidate", "My job search")
      await candidate.goto("/jobs")
      await candidate.getByRole("searchbox", { name: /Job title/ }).fill(role)
      await candidate.getByRole("button", { name: "Search jobs" }).click()
      await candidate.getByRole("link", { name: role, exact: true }).click()
      await candidate.getByRole("button", { name: "Save", exact: true }).click()
      const saved = candidate.getByRole("button", { name: "Saved", pressed: true })
      await expect(saved).toBeVisible()
      await candidate.reload()
      await expect(saved).toBeVisible()
    })

    await test.step("Upload a PDF and open the submitted application", async () => {
      await candidate.getByRole("button", { name: "Apply now" }).click()
      const dialog = candidate.getByRole("dialog")
      await dialog.locator('input[type="file"]').setInputFiles(pdf)
      const [upload] = await Promise.all([
        candidate.waitForResponse(response =>
          response.request().method() === "POST" && new URL(response.url()).pathname === "/api/upload"),
        dialog.getByRole("button", { name: "Submit Application" }).click(),
      ])
      expect(upload.status()).toBe(201)
      await candidate.getByRole("link", { name: /Track application/ }).click()
      await expect(candidate.getByRole("listitem").filter({ hasText: "Application submitted" })).toBeVisible()
    })

    await test.step("Review the uploaded file and shortlist the correct applicant", async () => {
      await signIn(employer, "employer1", "Hiring overview")
      await employer.getByRole("link", { name: "Manage " + role }).click()
      const row = employer.getByRole("article").filter({ hasText: "candidate@example.com" })
      const stage = row.getByRole("combobox", { name: "Stage for Alex Morgan" })
      await expect(stage).toHaveValue("applied")
      await row.getByRole("button", { name: /Alex Morgan/ }).click()
      const [download] = await Promise.all([
        employer.waitForEvent("download"),
        row.getByRole("button", { name: "Download résumé" }).click(),
      ])
      const received = await readFile(await download.path())
      expect(received.equals(await readFile(pdf)), "Downloaded résumé matches the uploaded file").toBe(true)
      await stage.selectOption("shortlisted")
      await expect(employer.getByText("Alex Morgan moved to Shortlisted.")).toBeVisible()
    })

    await test.step("Reload the candidate timeline and check both events in order", async () => {
      await candidate.reload()
      const application = candidate.getByRole("article").filter({ hasText: role })
      await expect(application.getByRole("button", { expanded: true })).toContainText("Shortlisted")
      await expect(application.getByRole("listitem")).toHaveText([/^Application submitted/, /^Shortlisted/])
    })

    await test.step("Sign out and verify both sessions stay signed out after reload", async () => {
      await signOut(candidate)
      await employer.reload()
      await expect(employer.getByRole("combobox", { name: "Stage for Alex Morgan" })).toHaveValue("shortlisted")
      await signOut(employer)
    })
  } finally {
    await employer.close()
  }
})
