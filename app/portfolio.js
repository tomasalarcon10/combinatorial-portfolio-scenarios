// Mirrors src/portfolio.py. Counts use BigInt so C(85, 42) is exact.
(function (g) {
  const WEEKS = 52;
  function comb(n, k) { if (k < 0 || k > n) return 0n; k = Math.min(k, n - k); let r = 1n; for (let i = 0; i < k; i++) r = r * BigInt(n - i) / BigInt(i + 1); return r; }
  function perm(n, k) { if (k < 0 || k > n) return 0n; let r = 1n; for (let i = 0; i < k; i++) r *= BigInt(n - i); return r; }
  function ewStats(idx, mu, cov) {
    const k = idx.length; let m = 0; for (const i of idx) m += mu[i]; m /= k;
    let v = 0; for (const i of idx) for (const j of idx) v += cov[i][j]; v /= k * k;
    return { mean_w: m, var_w: v, er: m * WEEKS, vol: Math.sqrt(Math.max(v, 0) * WEEKS) };
  }
  function treeStats(idx, leaves) {
    const k = idx.length;
    const rs = leaves.map(l => { let s = 0; for (const i of idx) s += l.r[i]; return s / k; });
    let ev = 0; leaves.forEach((l, j) => ev += l.p * rs[j]);
    let v = 0; leaves.forEach((l, j) => v += l.p * (rs[j] - ev) ** 2);
    let w = 0; for (let j = 1; j < rs.length; j++) if (rs[j] < rs[w]) w = j;
    return { leaf_r: rs, ev, sd: Math.sqrt(v), worst: rs[w], worst_leaf: w };
  }
  g.PF = { comb, perm, ewStats, treeStats };
})(typeof window !== "undefined" ? window : globalThis);
