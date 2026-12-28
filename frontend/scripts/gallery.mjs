import { readFile } from "node:fs/promises"

// Frame the captured pages at their original aspect ratios.
export async function renderGallery(browser, directory) {
  const page = await browser.newPage({ viewport: { width: 1600, height: 1200 } })
  const font = await readFile(new URL("../node_modules/@fontsource-variable/geist/files/geist-latin-wght-normal.woff2", import.meta.url))
  const mark = await readFile(new URL("../public/favicon.svg", import.meta.url), "utf8")

  async function board(name, title, screens) {
    const images = await Promise.all(screens.map(async screen => {
      const png = await readFile(directory + screen + ".png")
      return `<img src="data:image/png;base64,${png.toString("base64")}">`
    }))
    await page.setContent(`
      <style>
        @font-face { font-family: Geist; src: url(data:font/woff2;base64,${font.toString("base64")}) }
        body { margin:0; color:#0b2331; font-family:Geist;
          background:radial-gradient(ellipse at 85% 6%,#c6fbea,transparent 52%),
            linear-gradient(115deg,#a6efd4,#a2cce7 65%,#a6b9f8); }
        header { margin:52px 80px; display:flex; align-items:center; font-size:74px;
          font-weight:650; letter-spacing:-4px; gap:18px; }
        svg { width:78px; fill:currentColor; }
        span { margin-left:auto; font-size:44px; letter-spacing:-2px; font-weight:500; }
        main { display:flex; align-items:center; justify-content:center; gap:58px; height:920px; }
        img { width:406px; border:8px solid #12212e; border-radius:40px;
          box-shadow:0 30px 56px -15px #0a29475c, 0 3px 5px #10243f60; }
        .cover img:first-child { position:absolute; width:1180px; left:80px; top:210px; border-radius:24px; }
        .cover img:last-child { position:absolute; width:354px; right:80px; bottom:78px; }
      </style>
      <header>${mark} Ascent <span>${title}</span></header>
      <main class="${name}">${images.join("")}</main>
    `)
    await page.evaluate(() => document.fonts.ready)
    await page.screenshot({ path: directory + name + ".png" })
  }

  await board("cover", "Job search & hiring", ["desktop/home", "mobile/timeline"])
  await board("mobile-overview", "From application to review", [
    "mobile/job-details", "mobile/timeline", "mobile/hiring-overview",
  ])
  await page.close()
}
