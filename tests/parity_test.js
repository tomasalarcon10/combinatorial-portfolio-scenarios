// app/portfolio.js against src/portfolio.py, then the built page in Chromium.
const fs = require("fs"), path = require("path");
const root = path.resolve(__dirname, "..");
eval(fs.readFileSync(path.join(root, "app/portfolio.js"), "utf8"));
const D = JSON.parse(fs.readFileSync(path.join(root, "outputs/app_data.json"), "utf8"));
const P = JSON.parse(fs.readFileSync(path.join(root, "outputs/parity.json"), "utf8"));
let cBad = 0, worst = 0, leafBad = 0;
P.counts.forEach(([n, k, c, p]) => { if (PF.comb(n, k).toString() !== c || PF.perm(n, k).toString() !== p) cBad++; });
P.ports.forEach(q => {
  const s = PF.ewStats(q.idx, D.mu, D.cov), t = PF.treeStats(q.idx, D.leaves);
  for (const k of ["mean_w", "var_w", "er", "vol"]) worst = Math.max(worst, Math.abs(s[k] - q[k]));
  for (const k of ["ev", "sd", "worst"]) worst = Math.max(worst, Math.abs(t[k] - q[k]));
  if (t.worst_leaf !== q.worst_leaf) leafBad++;
});
console.log(`portfolio parity: ${P.counts.length} exact counts (${cBad} different), ${P.ports.length} portfolios (worst gap ${worst.toExponential(2)}, ${leafBad} worst-leaf differences)`);
(async () => {
  const { chromium } = require("playwright");
  const b = await chromium.launch(process.env.BP ? { executablePath: process.env.BP } : {});
  const p = await b.newPage({ viewport: { width: 1550, height: 950 } });
  const errs = []; p.on("pageerror", e => errs.push(String(e)));
  if (process.env.PLOTLY_JS) await p.route(/cdnjs/, r => r.fulfill({ path: process.env.PLOTLY_JS, contentType: "text/javascript" }));
  await p.goto("file://" + path.join(root, "outputs/portfolio_combinatorics.html"));
  await p.waitForTimeout(1200);
  const c41 = await p.evaluate(() => window.__count(41));
  const want41 = PF.comb(D.tick.length, 41).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  const k = await p.evaluate(() => window.__pick("Lowest volatility"));
  const idx = D.cand["Lowest volatility"].map(t => D.tick.indexOf(t)).sort((a, b) => a - b);
  const s = PF.ewStats(idx, D.mu, D.cov);
  if (process.env.SHOT) await p.screenshot({ path: process.env.SHOT });
  console.log(`browser: C(${D.tick.length},41) = ${c41}; lowest-vol portfolio shows ${k.join(" / ")} (engine ${(s.er * 100).toFixed(1)}%, ${(s.vol * 100).toFixed(1)}%); ${errs.length} page errors`);
  await b.close();
  const ok = cBad === 0 && worst < 1e-12 && leafBad === 0 && c41 === want41 && k[0] === (s.er * 100).toFixed(1) + "%" && errs.length === 0;
  console.log(ok ? "PASS" : "FAIL"); process.exit(ok ? 0 : 1);
})();
