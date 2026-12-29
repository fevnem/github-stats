"""The landing page.

One self-contained HTML document — no build step, no framework, no CDN. It is the
whole onboarding story: type a username, pick a palette, pick a design, watch the
card update, copy the snippet. The catalogue it renders is read from `palettes` and
`styles`, so the page can never drift from what the service actually supports.
"""

from __future__ import annotations

import json

from github_stats import palettes, styles
from github_stats.config import KINDS, VERSION

DATA = {
    "version": VERSION,
    "kinds": list(KINDS),
    "palettes": [
        {"name": name,
         "label": entry["label"],
         "dark": entry["dark"],
         "light": entry["light"]}
        for name, entry in palettes.PALETTES.items()
    ],
    "styles": [
        {"name": name, "label": styles.STYLE_INFO[name][0], "desc": styles.STYLE_INFO[name][1]}
        for name in styles.STYLE_NAMES
    ],
}

PAGE = r"""<!doctype html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>github-stats — contribution stats as SVG</title>
<meta name="description" content="Live GitHub contribution stats as self-contained SVG cards. Zero dependencies. Runs on a VPS, in Docker or on Vercel.">
<meta name="color-scheme" content="dark light">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'><rect width='32' height='32' rx='8' fill='%237c3aed'/><path d='M5 17h5l3-8 4 14 3-6h7' fill='none' stroke='%23fff' stroke-width='2.6' stroke-linecap='round' stroke-linejoin='round'/></svg>">
<style>
*,*::before,*::after{box-sizing:border-box}
:root{
  --bg:#06050d; --bg2:#0b0914; --panel:#0e0b18; --panel2:#0a0813; --stage:#090712;
  --ink:#f4f0ff; --dim:#a89cc8; --faint:#766a9c;
  --line:rgba(255,255,255,.085); --line2:rgba(255,255,255,.17);
  --field:rgba(255,255,255,.035); --field2:rgba(255,255,255,.07);
  --dot:rgba(255,255,255,.075);
  --a1:#ff5cf6; --a2:#8b5cf6; --a3:#2dd4ee;
  --shadow:0 34px 80px -36px rgba(0,0,0,.9);
  --radius:18px; --radius-sm:12px;
  --mono:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,monospace;
  --sans:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,Helvetica,Arial,sans-serif;
}
html[data-theme=light]{
  --bg:#f8f7fd; --bg2:#ffffff; --panel:#ffffff; --panel2:#fbfaff; --stage:#f6f4ff;
  --ink:#15102b; --dim:#5c5280; --faint:#8a80aa;
  --line:rgba(20,10,50,.10); --line2:rgba(20,10,50,.20);
  --field:rgba(20,10,50,.035); --field2:rgba(20,10,50,.065);
  --dot:rgba(20,10,50,.10);
  --a1:#d600d0; --a2:#6d28d9; --a3:#0891b2;
  --shadow:0 30px 60px -34px rgba(30,16,70,.35);
}
html{scroll-behavior:smooth;scroll-padding-top:76px}
body{
  margin:0;background:var(--bg);color:var(--ink);font-family:var(--sans);
  font-size:16px;line-height:1.6;-webkit-font-smoothing:antialiased;
  background-image:
    radial-gradient(1000px 480px at 8% -8%,color-mix(in srgb,var(--a2) 14%,transparent),transparent 70%),
    radial-gradient(900px 440px at 100% 0%,color-mix(in srgb,var(--a3) 9%,transparent),transparent 65%);
  background-repeat:no-repeat;
}
a{color:inherit;text-decoration:none}
img{max-width:100%}
button{font:inherit;color:inherit}
::selection{background:color-mix(in srgb,var(--a2) 45%,transparent)}
:focus-visible{outline:2px solid var(--a3);outline-offset:2px;border-radius:6px}
.wrap{max-width:1120px;margin:0 auto;padding-left:28px;padding-right:28px}
.mono{font-family:var(--mono)}
.skip{position:absolute;left:-999px;top:8px;z-index:60;background:var(--ink);color:var(--bg);padding:8px 14px;border-radius:8px;font-size:13px}
.skip:focus{left:12px}

/* top bar */
.top{
  position:sticky;top:0;z-index:40;backdrop-filter:blur(14px);
  background:color-mix(in srgb,var(--bg) 80%,transparent);
  border-bottom:1px solid var(--line);
}
.topbar{display:flex;align-items:center;gap:20px;height:60px}
.brand{display:flex;align-items:center;gap:10px;font-weight:700;letter-spacing:-.01em}
.mark{
  width:28px;height:28px;border-radius:8px;flex:none;display:grid;place-items:center;
  background:linear-gradient(135deg,var(--a1),var(--a2) 55%,var(--a3));
  box-shadow:0 6px 16px -6px color-mix(in srgb,var(--a1) 65%,transparent);
}
.mark svg{width:17px;height:17px}
.ver{
  font-size:10.5px;letter-spacing:.06em;color:var(--faint);border:1px solid var(--line);
  padding:2px 7px;border-radius:999px;font-weight:500;
}
.nav{margin-left:auto;display:flex;align-items:center;gap:22px;font-size:13.5px;color:var(--dim)}
.nav a{transition:color .16s}
.nav a:hover{color:var(--ink)}
.nav .ext{color:var(--ink);font-weight:600}
.nav .ext span{color:var(--a3)}
@media (max-width:760px){.nav a:not(.ext){display:none}}

/* hero */
.hero{display:grid;grid-template-columns:minmax(0,1.06fr) minmax(0,.94fr);gap:48px;align-items:center;padding-top:62px;padding-bottom:6px}
.eyebrow{
  display:inline-flex;align-items:center;gap:9px;margin:0 0 18px;
  font-family:var(--mono);font-size:11px;letter-spacing:.16em;text-transform:uppercase;color:var(--dim);
}
.eyebrow .dot{width:7px;height:7px;border-radius:50%;background:var(--a3);box-shadow:0 0 12px color-mix(in srgb,var(--a3) 80%,transparent)}
h1{font-size:clamp(36px,5.1vw,58px);line-height:1.03;letter-spacing:-.035em;margin:0 0 18px;font-weight:800}
h1 em{
  font-style:normal;background:linear-gradient(100deg,var(--a1),var(--a2) 48%,var(--a3));
  -webkit-background-clip:text;background-clip:text;color:transparent;
}
.lede{color:var(--dim);font-size:17px;line-height:1.62;margin:0;max-width:54ch}
.specs{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0;margin:30px 0 0;padding:16px 0 0;border-top:1px solid var(--line)}
.specs div{padding:0 12px;border-left:1px solid var(--line)}
.specs div:first-child{padding-left:0;border-left:0}
.specs dt{font-size:22px;font-weight:600;letter-spacing:-.02em;line-height:1.1}
.specs dd{margin:2px 0 0;font-size:10px;letter-spacing:.12em;text-transform:uppercase;color:var(--faint)}
.specimen{
  margin:0;border:1px solid var(--line);border-radius:var(--radius);overflow:hidden;
  background:var(--panel);box-shadow:var(--shadow);
}
.specimen-bar{display:flex;justify-content:space-between;gap:12px;padding:10px 14px;border-bottom:1px solid var(--line);
  font-size:11px;letter-spacing:.04em;color:var(--faint);background:var(--field)}
.specimen img{display:block;width:100%;height:auto;background:var(--stage)}
@media (max-width:920px){
  .hero{grid-template-columns:1fr;gap:34px;padding-top:46px}
  .specs{grid-template-columns:repeat(2,minmax(0,1fr));row-gap:16px}
  .specs div:nth-child(3){padding-left:0;border-left:0}
}

/* sections */
.sec{padding-top:66px}
.kicker{margin:0 0 10px;font-family:var(--mono);font-size:11px;letter-spacing:.16em;text-transform:uppercase;color:var(--faint)}
.kicker b{color:var(--a3);font-weight:500;margin-right:8px}
h2{font-size:clamp(23px,2.6vw,30px);letter-spacing:-.025em;line-height:1.15;margin:0;font-weight:750}
.sub{color:var(--dim);margin:8px 0 22px;font-size:15px;max-width:68ch}
code{font-family:var(--mono);font-size:12.5px;background:var(--field);border:1px solid var(--line);padding:1px 6px;border-radius:6px;color:var(--ink)}

/* studio */
.studio{
  border:1px solid var(--line);border-radius:var(--radius);overflow:hidden;
  background:linear-gradient(180deg,var(--field),transparent 140px),var(--panel);
  box-shadow:var(--shadow);
}
.toolbar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;padding:14px 16px;border-bottom:1px solid var(--line)}
.user{
  display:flex;align-items:center;gap:2px;flex:1 1 210px;min-width:190px;height:42px;padding:0 13px;
  border:1px solid var(--line);border-radius:var(--radius-sm);background:var(--field);transition:border-color .16s,box-shadow .16s;
}
.user:focus-within{border-color:color-mix(in srgb,var(--a2) 60%,var(--line2));box-shadow:0 0 0 3px color-mix(in srgb,var(--a2) 18%,transparent)}
.user span{color:var(--faint);font-size:13px}
.user input{border:0;background:none;outline:none;width:100%;height:100%;padding:0 0 0 2px;color:var(--ink);font-family:var(--mono);font-size:13.5px}
.seg{display:flex;gap:2px;padding:3px;height:42px;border:1px solid var(--line);border-radius:var(--radius-sm);background:var(--field)}
.seg button{border:0;background:none;height:100%;padding:0 13px;border-radius:9px;font-size:12.5px;font-weight:500;color:var(--dim);cursor:pointer;transition:color .14s,background .14s}
.seg button:hover{color:var(--ink)}
.seg button[aria-pressed=true]{color:var(--ink);background:linear-gradient(135deg,color-mix(in srgb,var(--a1) 26%,transparent),color-mix(in srgb,var(--a2) 34%,transparent));box-shadow:inset 0 0 0 1px var(--line2)}
.stage{
  display:grid;place-items:center;min-height:318px;padding:26px 22px;
  background:radial-gradient(var(--dot) 1px,transparent 1.4px) 0 0/18px 18px,var(--stage);
}
.stage img{display:block;max-width:100%;height:auto}
.metabar{display:flex;flex-wrap:wrap;gap:10px;align-items:center;padding:12px 16px;border-top:1px solid var(--line)}
.hint{font-size:11.5px;color:var(--faint);letter-spacing:.02em}
.hint.right{margin-left:auto}
.btn{
  display:inline-flex;align-items:center;gap:8px;height:38px;padding:0 14px;border-radius:10px;cursor:pointer;
  border:1px solid var(--line);background:var(--field);color:var(--ink);font-size:13px;font-weight:600;
  transition:transform .16s,border-color .16s,background .16s,filter .16s;
}
.btn:hover{border-color:var(--line2);background:var(--field2);transform:translateY(-1px)}
.btn.primary{
  border-color:transparent;color:#fff;background:linear-gradient(135deg,var(--a2),var(--a1));
  box-shadow:0 12px 26px -14px color-mix(in srgb,var(--a1) 85%,transparent);
}
.btn.primary:hover{filter:brightness(1.08)}
.btn.small{height:29px;padding:0 11px;font-size:12px;border-radius:8px}
.btn svg{width:15px;height:15px;flex:none}

/* palettes */
.swatches{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:10px}
.swatch{
  display:flex;align-items:center;gap:10px;height:48px;padding:0 12px 0 6px;cursor:pointer;
  border:1px solid var(--line);border-radius:var(--radius-sm);background:var(--panel);
  font-size:13.5px;font-weight:500;color:var(--dim);transition:transform .16s,border-color .16s,color .16s;
}
.swatch:hover{border-color:var(--line2);color:var(--ink);transform:translateY(-1px)}
.swatch[aria-pressed=true]{border-color:color-mix(in srgb,var(--a2) 55%,var(--line2));color:var(--ink);background:var(--field)}
.chip{width:42px;height:34px;border-radius:8px;flex:none;box-shadow:inset 0 0 0 1px rgba(255,255,255,.14)}
@media (max-width:860px){.swatches{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:480px){.swatches{grid-template-columns:repeat(2,minmax(0,1fr))}}

/* gallery */
.gallery{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.tile{
  display:flex;flex-direction:column;padding:0;text-align:left;cursor:pointer;overflow:hidden;
  border:1px solid var(--line);border-radius:var(--radius);background:var(--panel);
  transition:transform .18s,border-color .18s,box-shadow .18s;
}
.tile:hover{transform:translateY(-3px);border-color:var(--line2);box-shadow:var(--shadow)}
.tile[aria-pressed=true]{border-color:color-mix(in srgb,var(--a2) 60%,var(--line2));box-shadow:0 0 0 1px color-mix(in srgb,var(--a2) 35%,transparent)}
.tile .shot{display:grid;place-items:center;aspect-ratio:880/250;padding:12px;background:var(--stage);border-bottom:1px solid var(--line)}
.tile .shot img{display:block;width:100%;height:auto}
.tile .cap{display:block;padding:13px 15px 15px}
.tile .row{display:flex;align-items:baseline;justify-content:space-between;gap:10px}
.tile b{font-size:15px;font-weight:650;letter-spacing:-.01em}
.tile em{font-style:normal;font-family:var(--mono);font-size:11px;color:var(--faint)}
.tile i{display:block;font-style:normal;color:var(--dim);font-size:13px;line-height:1.5;margin-top:5px}
@media (max-width:900px){.gallery{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:560px){.gallery{grid-template-columns:1fr}}

/* embed */
.embed{display:grid;grid-template-columns:minmax(0,.82fr) minmax(0,1.18fr);gap:30px;align-items:start}
.points{list-style:none;margin:4px 0 0;padding:0;display:grid;gap:15px}
.points li{position:relative;padding-left:22px;color:var(--dim);font-size:14.5px;line-height:1.55}
.points li::before{content:"";position:absolute;left:0;top:7px;width:8px;height:8px;border-radius:3px;background:linear-gradient(135deg,var(--a1),var(--a2))}
.points b{color:var(--ink);font-weight:650}
.code{border:1px solid var(--line);border-radius:var(--radius);overflow:hidden;background:var(--panel);box-shadow:var(--shadow)}
.code-bar{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:9px 10px 9px 16px;border-bottom:1px solid var(--line);background:var(--field);font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--faint)}
pre{margin:0;padding:18px;overflow-x:auto;font-family:var(--mono);font-size:12.3px;line-height:1.8;color:var(--dim)}
@media (max-width:860px){.embed{grid-template-columns:1fr;gap:22px}}

/* endpoints */
.tables{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);gap:16px;align-items:start}
.panel{border:1px solid var(--line);border-radius:var(--radius);background:var(--panel);overflow:hidden;box-shadow:var(--shadow)}
table{width:100%;border-collapse:collapse;font-size:13.5px}
th,td{text-align:left;padding:11px 16px;vertical-align:top}
th{font-family:var(--mono);font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;font-weight:500;color:var(--faint);padding-top:14px;border-bottom:1px solid var(--line)}
td{border-bottom:1px solid var(--line);color:var(--dim);line-height:1.5}
tr:last-child td{border-bottom:0}
td:first-child{font-family:var(--mono);font-size:12.5px;color:var(--ink);white-space:nowrap}
@media (max-width:820px){.tables{grid-template-columns:1fr}}

/* footer */
.foot{margin-top:84px;border-top:1px solid var(--line);padding:22px 0 46px;color:var(--faint);font-size:13px}
.footbar{display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between}
.footbar .mono{letter-spacing:.04em;font-size:12px}

.toast{
  position:fixed;left:50%;bottom:28px;transform:translate(-50%,16px);opacity:0;pointer-events:none;z-index:60;
  background:var(--ink);color:var(--bg);padding:9px 18px;border-radius:999px;font-size:13px;font-weight:600;
  transition:opacity .22s,transform .22s;
}
.toast[data-on]{opacity:1;transform:translate(-50%,0)}
@media (max-width:560px){
  .wrap{padding-left:18px;padding-right:18px}
  .sec{padding-top:52px}
  .toolbar{padding:12px}
  .stage{padding:16px;min-height:220px}
}
</style>
</head>
<body>
<a class="skip" href="#studio">Skip to the studio</a>

<header class="top">
  <div class="wrap topbar">
    <a class="brand" href="/">
      <span class="mark" aria-hidden="true">
        <svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 13h4l2.6-6.2 3.9 11.4 2.7-5.2H21"/></svg>
      </span>
      <span>github-stats</span>
      <span class="ver mono">v__VERSION__</span>
    </a>
    <nav class="nav" aria-label="Sections">
      <a href="#studio">Studio</a>
      <a href="#palettes">Palettes</a>
      <a href="#designs">Designs</a>
      <a href="#embed">Embed</a>
      <a href="#routes">Endpoints</a>
      <a class="ext" href="https://github.com/fevnem/github-stats" target="_blank" rel="noopener">GitHub <span aria-hidden="true">&#8599;</span></a>
    </nav>
  </div>
</header>

<main>
  <section class="wrap hero">
    <div>
      <p class="eyebrow"><span class="dot" aria-hidden="true"></span>Live GitHub stats &#183; self-contained SVG</p>
      <h1>Contribution stats,<br>drawn as <em>SVG</em>.</h1>
      <p class="lede">A live stats service you can embed in a README, a site or a dashboard. No chart library, no screenshot, no third-party host that quietly dies — one small Python service draws the card and returns it.</p>
      <dl class="specs">
        <div><dt class="mono">0</dt><dd class="mono">dependencies</dd></div>
        <div><dt class="mono">__STYLE_COUNT__</dt><dd class="mono">designs</dd></div>
        <div><dt class="mono">__PALETTE_COUNT__</dt><dd class="mono">palettes</dd></div>
        <div><dt class="mono">__KINDS_COUNT__</dt><dd class="mono">card types</dd></div>
      </dl>
    </div>
    <figure class="specimen">
      <div class="specimen-bar mono"><span>/activity?style=board</span><span>880 &#215; 250</span></div>
      <img id="specimen" alt="Example contribution activity card for sindresorhus"
           src="/activity?user=sindresorhus&amp;theme=dark&amp;palette=aurora&amp;style=board">
    </figure>
  </section>

  <section class="wrap sec" id="studio">
    <p class="kicker"><b>01</b>Studio</p>
    <h2>One username, any card.</h2>
    <p class="sub">Type a GitHub username, pick a card, a theme and a palette. The preview, the URL and the embed snippet follow.</p>
    <div class="studio">
      <div class="toolbar">
        <label class="user">
          <span class="mono">user/</span>
          <input id="user" value="sindresorhus" spellcheck="false" autocomplete="off" aria-label="GitHub username">
        </label>
        <div class="seg" id="kinds" role="group" aria-label="Card type"></div>
        <div class="seg" id="themes" role="group" aria-label="Theme">
          <button type="button" data-theme="dark" aria-pressed="true">Dark</button>
          <button type="button" data-theme="light" aria-pressed="false">Light</button>
        </div>
        <div class="seg" id="motions" role="group" aria-label="Motion">
          <button type="button" data-motion="1" aria-pressed="true">Animated</button>
          <button type="button" data-motion="0" aria-pressed="false">Static</button>
        </div>
      </div>
      <div class="stage"><img id="preview" alt="Selected card preview"></div>
      <div class="metabar">
        <button type="button" class="btn primary" id="copyurl">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="11" height="11" rx="2.5"/><path d="M15 5.5A2.5 2.5 0 0 0 12.5 3h-6A3.5 3.5 0 0 0 3 6.5v6A2.5 2.5 0 0 0 5.5 15"/></svg>
          Copy image URL
        </button>
        <button type="button" class="btn" id="copysnippet">Copy snippet</button>
        <span class="hint mono" id="dims"></span>
        <span class="hint mono right" id="styleName"></span>
      </div>
    </div>
  </section>

  <section class="wrap sec" id="palettes">
    <p class="kicker"><b>02</b>Palettes</p>
    <h2>Six colour schemes.</h2>
    <p class="sub">Every card, every design, in any of them — each tuned for dark and for light.</p>
    <div class="swatches" id="paletteList"></div>
  </section>

  <section class="wrap sec" id="designs">
    <p class="kicker"><b>03</b>Designs</p>
    <h2>The same year, drawn __STYLE_COUNT__ ways.</h2>
    <p class="sub">Every activity design shares one 880&#215;250 canvas, so swapping one for another never reflows a README. Pick one — the studio and the snippet follow.</p>
    <div class="gallery" id="gallery"></div>
  </section>

  <section class="wrap sec" id="embed">
    <p class="kicker"><b>04</b>Embed</p>
    <h2>Paste it into a README.</h2>
    <p class="sub">The <span class="mono">&lt;picture&gt;</span> element follows the reader's colour scheme, so the card never sits on the wrong background.</p>
    <div class="embed">
      <ul class="points">
        <li><b>Theme-aware.</b> One snippet carries the dark and the light card; the browser picks the right one.</li>
        <li><b>Live.</b> Every request re-reads the public contribution calendar — nothing to schedule, nothing to keep in sync.</li>
        <li><b>Portable.</b> The URL carries every choice: user, palette, style, motion.</li>
      </ul>
      <div class="code">
        <div class="code-bar"><span class="mono">Markdown</span><button type="button" class="btn small" data-copy="snippet">Copy snippet</button></div>
        <pre id="snippet"></pre>
      </div>
    </div>
  </section>

  <section class="wrap sec" id="routes">
    <p class="kicker"><b>05</b>Endpoints</p>
    <h2>Three routes, one shape.</h2>
    <p class="sub">Swap <code>theme</code>, <code>palette</code>, <code>style</code> or <code>motion</code> to change the result.</p>
    <div class="tables">
      <div class="panel">
        <table>
          <thead><tr><th>Route</th><th>Draws</th></tr></thead>
          <tbody>
            <tr><td>/activity</td><td>Weekly totals — __STYLE_COUNT__ designs, default <code>board</code></td></tr>
            <tr><td>/streak</td><td>Totals, current streak, longest streak</td></tr>
            <tr><td>/field</td><td>The year as an isometric field of tiles</td></tr>
          </tbody>
        </table>
      </div>
      <div class="panel">
        <table>
          <thead><tr><th>Parameter</th><th>Values</th></tr></thead>
          <tbody>
            <tr><td>user</td><td>Required. Any GitHub username.</td></tr>
            <tr><td>theme</td><td><code>dark</code> (default) or <code>light</code></td></tr>
            <tr><td>palette</td><td id="tp"></td></tr>
            <tr><td>style</td><td id="ts"></td></tr>
            <tr><td>motion</td><td><code>1</code> (default) or <code>0</code> to freeze the entrance animation</td></tr>
          </tbody>
        </table>
      </div>
    </div>
  </section>
</main>

<footer class="foot">
  <div class="wrap footbar">
    <span>No account, no token, no tracking — reads the public contribution calendar.</span>
    <span class="mono">MIT &#183; v__VERSION__</span>
  </div>
</footer>

<div class="toast" id="toast" role="status">Copied</div>

<script>
const DATA = /*__DATA__*/;
const SIZES = {field:[900,400], streak:[520,200], activity:[880,250]};
const state = {user:"sindresorhus", theme:"dark", palette:"aurora", kind:"activity", style:"board", motion:"1"};
const $ = (id) => document.getElementById(id);
let snippetText = "";

/* Escape anything a visitor typed before it goes back into markup. */
function h(value) {
  return String(value).replace(/[&<>"']/g, (c) =>
    ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}

function query(extra) {
  return new URLSearchParams(Object.assign(
    {user: state.user, theme: state.theme, palette: state.palette,
     style: state.style, motion: state.motion}, extra)).toString();
}
function url(kind, extra) { return location.origin + "/" + (kind || state.kind) + "?" + query(extra); }

let toastTimer;
function toast(text) {
  const el = $("toast");
  el.textContent = text; el.setAttribute("data-on", "");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.removeAttribute("data-on"), 1600);
}
function copy(text, what) {
  const done = () => toast(what + " copied");
  if (navigator.clipboard && window.isSecureContext) {
    navigator.clipboard.writeText(text).then(done, () => { fallback(text); done(); });
  } else { fallback(text); done(); }
}
function fallback(text) {
  const area = document.createElement("textarea");
  area.value = text; area.setAttribute("readonly", "");
  area.style.position = "fixed"; area.style.top = "-1000px";
  document.body.appendChild(area); area.select();
  try { document.execCommand("copy"); } catch (error) { toast("Copy failed"); }
  document.body.removeChild(area);
}

/* ---------- build the controls from the catalogue ---------- */
const kindOrder = ["activity", "streak", "field"].filter((k) => DATA.kinds.includes(k));
$("kinds").innerHTML = kindOrder.map((kind) =>
  `<button type="button" data-kind="${h(kind)}" aria-pressed="${kind === state.kind}">${h(kind[0].toUpperCase() + kind.slice(1))}</button>`
).join("");

$("paletteList").innerHTML = DATA.palettes.map((p) =>
  `<button type="button" class="swatch" data-palette="${h(p.name)}" aria-pressed="${p.name === state.palette}">
     <span class="chip" style="background:linear-gradient(135deg,${h(p.dark[0])},${h(p.dark[1])} 55%,${h(p.dark[2])})"></span>${h(p.label)}
   </button>`
).join("");

$("gallery").innerHTML = DATA.styles.map((s) =>
  `<button type="button" class="tile" data-style="${h(s.name)}" aria-pressed="${s.name === state.style}">
     <span class="shot"><img data-style-img="${h(s.name)}" loading="lazy" alt="${h(s.label)} design"></span>
     <span class="cap">
       <span class="row"><b>${h(s.label)}</b><em>style=${h(s.name)}</em></span>
       <i>${h(s.desc)}</i>
     </span>
   </button>`
).join("");

$("tp").innerHTML = DATA.palettes.map((p) => `<code>${h(p.name)}</code>`).join(" ");
$("ts").innerHTML = DATA.styles.map((s) => `<code>${h(s.name)}</code>`).join(" ");

/* ---------- render ---------- */
function paint() {
  document.documentElement.setAttribute("data-theme", state.theme);
  const press = (selector, key, value) => document.querySelectorAll(selector)
    .forEach((b) => b.setAttribute("aria-pressed", String(b.dataset[key] === value)));
  press("#themes button", "theme", state.theme);
  press("#kinds button", "kind", state.kind);
  press("#motions button", "motion", state.motion);
  press("[data-palette]", "palette", state.palette);
  press("[data-style]", "style", state.style);

  DATA.palettes.forEach((p) => {
    const chip = document.querySelector(`[data-palette="${p.name}"] .chip`);
    const c = p[state.theme];
    if (chip && c) chip.style.background = `linear-gradient(135deg,${c[0]},${c[1]} 55%,${c[2]})`;
  });

  const preview = $("preview");
  preview.src = url();
  preview.alt = `${state.kind} card for ${state.user}`;
  const size = SIZES[state.kind] || SIZES.activity;
  $("dims").textContent = `${size[0]}×${size[1]} · ${state.kind}.svg`;
  $("styleName").textContent = state.kind === "activity"
    ? (DATA.styles.find((s) => s.name === state.style) || {}).label : "";

  $("specimen").src = url("activity", {style: "board", user: "sindresorhus"});
  document.querySelectorAll("[data-style-img]").forEach((img) =>
    img.src = url("activity", {style: img.dataset.styleImg}));

  const dark = url(null, {theme: "dark"});
  const light = url(null, {theme: "light"});
  snippetText =
`<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="${dark}">
    <source media="(prefers-color-scheme: light)" srcset="${light}">
    <img width="100%" alt="Contribution stats for ${state.user}" src="${light}">
  </picture>
</p>`;
  $("snippet").textContent = snippetText;
}

let typing;
$("user").addEventListener("input", (event) => {
  const value = event.target.value.trim() || "sindresorhus";
  clearTimeout(typing);
  typing = setTimeout(() => { state.user = value; paint(); }, 220);
});
$("kinds").addEventListener("click", (event) => {
  const kind = event.target.closest("[data-kind]");
  if (kind) { state.kind = kind.dataset.kind; paint(); }
});
$("themes").addEventListener("click", (event) => {
  const theme = event.target.closest("[data-theme]");
  if (theme) { state.theme = theme.dataset.theme; paint(); }
});
$("motions").addEventListener("click", (event) => {
  const motion = event.target.closest("[data-motion]");
  if (motion) { state.motion = motion.dataset.motion; paint(); }
});
$("paletteList").addEventListener("click", (event) => {
  const swatch = event.target.closest("[data-palette]");
  if (swatch) { state.palette = swatch.dataset.palette; paint(); }
});
$("gallery").addEventListener("click", (event) => {
  const tile = event.target.closest("[data-style]");
  if (tile) { state.style = tile.dataset.style; state.kind = "activity"; paint(); }
});
$("copyurl").addEventListener("click", () => copy(url(), "Image URL"));
$("copysnippet").addEventListener("click", () => copy(snippetText, "Snippet"));
document.querySelector('[data-copy="snippet"]').addEventListener("click", () =>
  copy(snippetText, "Snippet"));

// The whole view is a URL — ?user= &theme= &palette= &style= &kind= &motion= — so a
// configured preview can be linked or bookmarked.
const link = new URL(window.location.href).searchParams;
const pick = (key, allowed) => {
  const value = link.get(key);
  return value && allowed.includes(value) ? value : null;
};

state.user = (link.get("user") || state.user).trim() || state.user;
$("user").value = state.user;
state.theme = pick("theme", ["dark", "light"])
  || ((window.matchMedia && window.matchMedia("(prefers-color-scheme: light)").matches)
      ? "light" : "dark");
state.palette = pick("palette", DATA.palettes.map((p) => p.name)) || state.palette;
state.style = pick("style", DATA.styles.map((s) => s.name)) || state.style;
state.kind = pick("kind", DATA.kinds) || state.kind;
state.motion = pick("motion", ["0", "1"]) || state.motion;

paint();
</script>
</body>
</html>
"""


def page() -> str:
    """The landing page, with the catalogue and the version injected."""
    return (PAGE
            .replace("/*__DATA__*/", json.dumps(DATA, separators=(",", ":")))
            .replace("__VERSION__", VERSION)
            .replace("__KINDS_COUNT__", str(len(KINDS)))
            .replace("__STYLE_COUNT__", str(len(styles.STYLE_NAMES)))
            .replace("__PALETTE_COUNT__", str(len(palettes.PALETTES))))
