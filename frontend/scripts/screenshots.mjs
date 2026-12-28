import { renderGallery } from "./gallery.mjs"
import { chromium } from "@playwright/test"
import { fileURLToPath } from "node:url"

const baseURL = new URL(process.env.ASCENT_WEB_URL || "http://localhost:5173")
if (!["localhost", "127.0.0.1", "[::1]"].includes(baseURL.hostname)) {
  throw new Error("Only run against a locally seeded instance.")
}

const output = fileURLToPath(new URL("../../docs/screenshots/", import.meta.url))
const browser = await chromium.launch({ channel: process.env.PLAYWRIGHT_CHANNEL })

async function session(account) {
  const page = await browser.newPage({
    baseURL: baseURL.origin,
    viewport: { width: 1440, height: 1050 },
    deviceScaleFactor: 2,
    locale: "en-US",
    timezoneId: "UTC",
    reducedMotion: "reduce",
  })
  await page.route("**/*", route => {
    const { hostname } = new URL(route.request().url())
    return hostname === baseURL.hostname ? route.continue() : route.abort()
  })
  page.setDefaultTimeout(10000)
  if (account) {
    await page.goto("/login")
    await page.getByLabel("Email", { exact: true }).fill(account + "@example.com")
    await page.getByLabel("Password", { exact: true }).fill("password123")
    await page.getByRole("button", { name: "Sign In", exact: true }).click()
    await page.waitForURL("**/dashboard")
  }
  return page
}

async function capture(page, name, height, mobile = false, scrollTo) {
  const width = mobile ? 412 : 1440
  await page.setViewportSize({ width, height })
  await page.mouse.move(0, 0)
  await page.evaluate(async () => {
    await document.fonts.ready
    await Promise.all([...document.images].map(image => image.decode()))
    window.scrollTo(0, 0)
  })
  if (scrollTo) await scrollTo.evaluate(el => window.scrollTo(0, el.getBoundingClientRect().top - 84))
  if (await page.getByRole("alert").count() || await page.evaluate(() => document.body.scrollWidth > innerWidth)) {
    throw new Error("Check layout and API responses for " + name)
  }
  const path = output + (mobile ? "mobile/" : "desktop/") + name + ".png"
  await page.screenshot({ path, animations: "disabled" })
  console.log(path)
}

try {
  const home = await session()
  await home.goto("/")
  await home.getByRole("link", { name: "Frontend Engineer", exact: true }).waitFor()
  await capture(home, "home", 1020)
  await capture(home, "home", 915, true)
  await home.close()

  const candidate = await session("candidate")
  const submission = candidate.getByRole("button", { name: /Software Engineer.*Shortlisted/ })
  await submission.waitFor()
  await candidate.getByText("Saved job deadlines").waitFor()
  await candidate.getByText("4 of 4").waitFor()
  await capture(candidate, "applications", 1010)
  await submission.click()
  await candidate.getByText("Application history").waitFor()
  await capture(candidate, "timeline", 982)
  await capture(candidate, "timeline", 934, true)

  await candidate.setViewportSize({ width: 1440, height: 1050 })
  await candidate.goto("/jobs")
  await candidate.getByRole("button", { name: "Save Frontend Engineer", pressed: true }).waitFor()
  await candidate.getByRole("button", { name: "Grid view" }).click()
  await capture(candidate, "job-search", 860)
  await candidate.getByRole("link", { name: "Frontend Engineer", exact: true }).click()
  const apply = candidate.getByRole("button", { name: "Apply now" })
  await apply.waitFor()
  await capture(candidate, "job-details", 900)
  await capture(candidate, "job-details", 872, true)
  await candidate.setViewportSize({ width: 1440, height: 900 })
  await apply.click()
  await candidate.getByLabel("Use my default résumé").check()
  await candidate.getByLabel("Cover Letter", { exact: false }).fill(
    "I built a React dashboard that helps engineers trace failed releases back to service logs. I’d love to bring that experience to Relaybase and make release comparisons accessible to keyboard users."
  )
  await capture(candidate, "apply", 900)
  await candidate.close()

  const employer = await session("employer1")
  const posting = employer.getByRole("link", { name: "Manage Software Engineer" })
  await posting.waitFor()
  await employer.getByText("Application stages").waitFor()
  await capture(employer, "hiring-overview", 1040)
  await capture(employer, "hiring-overview", 896, true)
  await employer.setViewportSize({ width: 1440, height: 1050 })
  await posting.click()
  const review = employer.getByRole("button", { name: /Alex Morgan/ })
  await review.waitFor()
  await capture(employer, "pipeline", 970)
  await review.click()
  const resume = employer.getByRole("button", { name: "Download résumé" })
  await resume.waitFor()
  await capture(employer, "review", 1020)
  await capture(employer, "review", 852, true, employer.getByRole("heading", { name: "Candidate pipeline" }))
  const download = employer.waitForEvent("download")
  await resume.click()
  if (await (await download).failure()) throw new Error("Sample résumé download failed")
  await renderGallery(browser, output)
} finally {
  await browser.close()
}
