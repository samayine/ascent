import { expect, test } from "@playwright/test"

const candidate = { id: "candidate", role: "candidate", first_name: "Maya", last_name: "Chen" }

test("login keeps tokens out of web storage and reload restores session via refresh", async ({ page }) => {
  let refreshed = 0
  await page.route("/api/auth/refresh", route => {
    refreshed++
    if (refreshed === 1) return route.fulfill({ status: 401, json: { detail: "Missing refresh session" } })
    return route.fulfill({ json: { access_token: "rotated-session", token_type: "bearer" } })
  })
  await page.route("/api/auth/login", route => {
    return route.fulfill({ json: { access_token: "initial-session", token_type: "bearer" } })
  })
  await page.route("/api/auth/me", route => route.fulfill({ json: candidate }))
  await page.route("/api/me/applications", route => route.fulfill({ json: [] }))
  await page.route("/api/me/saved-jobs", route => route.fulfill({ json: [] }))
  await page.route("/api/users/me/profile", route => route.fulfill({ json: { ...candidate, profile: null } }))

  await page.goto("/login")
  await page.getByLabel("Email").fill("maya@example.org")
  await page.getByLabel("Password", { exact: true }).fill("password123")
  await page.getByRole("button", { name: "Sign In", exact: true }).click()
  await expect(page.getByRole("heading", { name: "My job search" })).toBeVisible()

  const storage = await page.evaluate(() => ({
    local: Object.keys(localStorage),
    session: Object.keys(sessionStorage),
  }))
  expect(storage).toEqual({ local: [], session: [] })

  await page.reload()
  await expect(page.getByRole("heading", { name: "My job search" })).toBeVisible()
  expect(refreshed).toBe(2)
})

test("concurrent 401 responses trigger a single refresh request and retry cleanly", async ({ page }) => {
  let refreshCount = 0
  let bootRefreshDone = false
  await page.route("/api/auth/refresh", async route => {
    refreshCount++
    if (!bootRefreshDone) {
      bootRefreshDone = true
      return route.fulfill({ json: { access_token: "expired-token", token_type: "bearer" } })
    }
    await new Promise(resolve => setTimeout(resolve, 100))
    return route.fulfill({ json: { access_token: "fresh-token", token_type: "bearer" } })
  })
  await page.route("/api/auth/me", route => route.fulfill({ json: candidate }))
  const guard = (body: unknown) => (route: Parameters<Parameters<typeof page.route>[1]>[0]) => {
    if (route.request().headers().authorization !== "Bearer fresh-token") {
      return route.fulfill({ status: 401, json: { detail: "Expired" } })
    }
    return route.fulfill({ json: body })
  }
  await page.route("/api/me/applications", guard([]))
  await page.route("/api/me/saved-jobs", guard([]))
  await page.route("/api/users/me/profile", guard({ ...candidate, profile: null }))

  await page.goto("/dashboard")
  await expect(page.getByRole("heading", { name: "My job search" })).toBeVisible()
  await expect(page.getByText("No applications yet")).toBeVisible()
  // 1 initial boot refresh + 1 shared refresh for all three parallel 401s.
  expect(refreshCount).toBe(2)
})

test("sign out revokes server session and redirects to login", async ({ page }) => {
  let logoutCalls = 0
  await page.route("/api/auth/refresh", route => route.fulfill({
    json: { access_token: "active-session", token_type: "bearer" },
  }))
  await page.route("/api/auth/logout", route => {
    logoutCalls++
    return route.fulfill({ status: 204 })
  })
  await page.route("/api/auth/me", route => route.fulfill({ json: candidate }))
  await page.route("/api/me/applications", route => route.fulfill({ json: [] }))
  await page.route("/api/me/saved-jobs", route => route.fulfill({ json: [] }))
  await page.route("/api/users/me/profile", route => route.fulfill({ json: { ...candidate, profile: null } }))

  await page.goto("/dashboard")
  await page.getByRole("button", { name: "Sign out" }).click()
  await expect(page).toHaveURL(/\/login/)
  expect(logoutCalls).toBe(1)
})

test("a failed logout stays visible and can be retried", async ({ page }) => {
  let unavailable = true
  await page.route("/api/auth/refresh", route => route.fulfill({ json: { access_token: "session" } }))
  await page.route("/api/auth/me", route => route.fulfill({ json: candidate }))
  await page.route("/api/auth/logout", route => route.fulfill({ status: unavailable ? 503 : 204 }))
  await page.goto("/settings")
  const logout = page.getByRole("button", { name: "Sign out" })
  await logout.click()
  await expect(page.getByRole("alert")).toContainText("Could not sign out")
  await expect(page).toHaveURL(/\/settings/)
  unavailable = false
  await logout.click()
  await expect(page).toHaveURL(/\/login/)
})

test("two tabs serialize renewal and clear account data together on logout", async ({ page, context }) => {
  const second = await context.newPage()
  let active = 0
  let peak = 0
  await context.route("/api/auth/refresh", async route => {
    active++
    peak = Math.max(peak, active)
    await new Promise(resolve => setTimeout(resolve, 250))
    active--
    await route.fulfill({ json: { access_token: "session" } })
  })
  await context.route("/api/auth/me", route => route.fulfill({ json: candidate }))
  await Promise.all([page.goto("/settings"), second.goto("/settings")])
  for (const tab of [page, second]) await expect(tab.getByRole("button", { name: "Sign out" })).toBeVisible()
  expect(peak).toBe(1)
  await context.route("/api/auth/logout", route => route.fulfill({ status: 204 }))
  await page.getByRole("button", { name: "Sign out" }).click()
  await expect(second).toHaveURL(/\/login/)
  await expect(second.getByRole("button", { name: "Sign out" })).toHaveCount(0)
})

test("a renewed session cannot replay a write as a different user", async ({ page }) => {
  let requests = 0
  let refreshes = 0
  await page.route("/api/auth/refresh", route => route.fulfill({
    json: { access_token: ++refreshes === 1 ? "original" : "different" },
  }))
  await page.route("/api/auth/me", route => route.fulfill({
    json: route.request().headers().authorization === "Bearer original" ? candidate : { ...candidate, id: "other" },
  }))
  await page.route("/api/users/me/account", route => {
    requests++
    return route.fulfill({ status: 401, json: {} })
  })
  await page.goto("/settings")
  await page.getByLabel("First Name").fill("New")
  await page.getByRole("button", { name: "Save Changes" }).click()
  await expect(page).toHaveURL(/\/login/)
  expect(requests).toBe(1)
})

test("refresh during an application preserves the draft after a failed submission", async ({ page }) => {
  let refreshes = 0
  let submissions = 0
  await page.route("/api/auth/refresh", route => route.fulfill({
    json: { access_token: ++refreshes === 1 ? "old" : "new" },
  }))
  await page.route("/api/auth/me", route => route.fulfill({ json: candidate }))
  await page.route("/api/jobs/design", route => route.fulfill({ json: {
    id: "design", title: "Designer", status: "active", company: { name: "North" }, has_applied: false,
  } }))
  await page.route("/api/users/me/profile", route => route.fulfill({
    json: { profile: { default_resume_url: "/uploads/00000000-0000-4000-8000-000000000001.pdf" } },
  }))
  await page.route("/api/jobs/design/apply", route => {
    submissions++
    const expired = route.request().headers().authorization === "Bearer old"
    return route.fulfill({ status: expired ? 401 : 409, json: { detail: "Please check your application" } })
  })
  await page.goto("/jobs/design")
  await page.getByRole("button", { name: "Apply now" }).click()
  await page.getByRole("checkbox").check()
  await page.getByLabel(/Cover Letter/i).fill("Keep my draft")
  await page.getByRole("button", { name: "Submit Application" }).click()
  await expect(page.getByRole("alert")).toContainText("Please check your application")
  await expect(page.getByLabel(/Cover Letter/i)).toHaveValue("Keep my draft")
  expect(submissions).toBe(2)
  expect(refreshes).toBe(2)
})
