# Ascent screenshots

[Cover](cover.png) · [Mobile overview](mobile-overview.png)

![Ascent job search on desktop and the application timeline on mobile](cover.png)

These screens use fictional records from the [local seed](../../README.md#optional-sample-data). The candidate timeline and employer review show the same application for Software Engineer at Relaybase.

| Workflow | Desktop | Mobile |
| --- | --- | --- |
| Discover openings | [Home](desktop/home.png) · [Search](desktop/job-search.png) | [Home](mobile/home.png) |
| Apply to a role | [Job details](desktop/job-details.png) · [Application form](desktop/apply.png) | [Job details](mobile/job-details.png) |
| Track applications | [Dashboard](desktop/applications.png) · [Timeline](desktop/timeline.png) | [Timeline](mobile/timeline.png) |
| Manage postings | [Hiring overview](desktop/hiring-overview.png) | [Hiring overview](mobile/hiring-overview.png) |
| Review candidates | [Pipeline](desktop/pipeline.png) · [Submission](desktop/review.png) | [Submission](mobile/review.png) |

## Refresh the gallery

Start the web app and API with a freshly seeded database and matching upload directory. Use the same hostname for both servers. Run these commands from `frontend/`.

```bash
npx playwright install chromium
npm run screenshots
```

To use installed Chrome, run `PLAYWRIGHT_CHANNEL=chrome npm run screenshots`. Set `ASCENT_WEB_URL` if the web app runs on a different local origin. The default is `http://localhost:5173`.

The script signs in with both sample accounts and downloads the sample résumé to verify access. It fills the application form without submitting it. The command overwrites the PNGs in this directory and its subdirectories. Dates reflect when the database was seeded.

The desktop and mobile captures use 1440 and 412 CSS pixels respectively, at twice the display resolution. The two overview images use those captures in 1600 × 1200 layouts.
