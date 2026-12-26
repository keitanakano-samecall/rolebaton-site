// samecall.ai/app/api/* … 画面モックのデータを D1 に読み書きする（ロジック・入力チェックは持たない）
// samecall.ai/app/api/import/sheet … 共有リンクで公開された Google スプレッドシートを CSV で読む
// samecall.ai/mcp/<token> … 判断台帳の MCP サーバー（mcp.js）
import { mcp } from "./mcp.js";
// 画面の状態のうち、残すものだけをテーブルに分けて保存する
const T = {
  hs:     ["handovers",   {name:"nm", dept:"dept", kind:"kind", leave_date:"leave"}],
  ds:     ["decisions",   {scene:"sc", rule:"rule", exception:"exc", category:"cat", depends_on:"dep", registered_by:"by", registered_at:"dt"}],
  iss:    ["issues",      {name:"nm", kind:"kind", status:"st", owner:"ow", standard_id:"std"}],
  cand:   ["candidates",  {who:"who", quote:"quote", scene:"sc", status:"st"}],
  people: ["people",      {name:"nm", dept:"dept", title:"title", status:"st"}],
  org:    ["departments", {name:"nm", parent:"parent", head:"head"}],
  ai:     ["ai_skills",   {mode:"mode", status:"st"}],
  wf:     ["ai_handoffs", {name:"nm"}],
  gr:     ["guardrails",  {kind:"kind", name:"nm", status:"st"}],
  aic:    ["ai_clients",  {name:"nm", status:"st"}],
  log:    ["ai_logs",     {at:0, ai:1, user_name:2, question:3, result:4, decision_id:5}],
  meta:   ["meta",        {}],
};
const MAX = 1 << 20;
const json = (body, status = 200) => new Response(JSON.stringify(body), {status, headers: {"content-type": "application/json; charset=utf-8", "cache-control": "no-store"}});
const wsOf = url => (url.searchParams.get("ws") || "demo").replace(/[^a-z0-9-]/gi, "").slice(0, 40) || "demo";
const str = v => v == null ? null : typeof v === "object" ? JSON.stringify(v) : String(v);

async function state(env, ws) {
  const out = {};
  const rs = await env.DB.batch(Object.values(T).map(([t]) => env.DB.prepare(`SELECT id, data FROM ${t} WHERE ws = ? ORDER BY ord`).bind(ws)));
  Object.keys(T).forEach((k, i) => { out[k] = rs[i].results.map(r => ({id: r.id, data: JSON.parse(r.data)})); });
  return out;
}

function upsert(env, ws, k, row, i, now) {
  const [t, cols] = T[k], names = Object.keys(cols), d = row.data;
  const vals = names.map(n => str(d == null ? null : d[cols[n]]));
  const all = ["ws", "id", "ord", "data", "updated_at", ...names];
  const set = all.slice(2).map(c => `${c} = excluded.${c}`).join(", ");
  return env.DB.prepare(`INSERT INTO ${t} (${all.join(", ")}) VALUES (${all.map(() => "?").join(", ")}) ON CONFLICT (ws, id) DO UPDATE SET ${set}`)
    .bind(ws, String(row.id), Number.isFinite(row.ord) ? row.ord : i, JSON.stringify(d), now, ...vals);
}

// docs.google.com の決まった書き出し先だけを読む（任意の URL は読まない）
async function sheet(u) {
  const m = String(u || "").match(/^https:\/\/docs\.google\.com\/spreadsheets\/d\/([A-Za-z0-9_-]{20,100})(?:[\/?#]|$)/);
  if (!m) return [{error: "url"}, 400];
  const g = String(u).match(/[?#&]gid=(\d{1,12})/);
  const r = await fetch(`https://docs.google.com/spreadsheets/d/${m[1]}/export?format=csv${g ? "&gid=" + g[1] : ""}`, {redirect: "follow"});
  if (!r.ok || !(r.headers.get("content-type") || "").includes("text/csv")) return [{error: "private"}, 403];
  const csv = await r.text();
  if (csv.length > MAX) return [{error: "too large"}, 413];
  const cd = r.headers.get("content-disposition") || "", fn = cd.match(/filename\*=UTF-8''([^;]+)/i);
  let name = "";
  try { name = fn ? decodeURIComponent(fn[1]).replace(/\.csv$/i, "") : ""; } catch (e) {}
  return [{csv, name}, 200];
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const mm = url.pathname.match(/^\/mcp(?:\/([A-Za-z0-9_-]{1,80}))?\/?$/);
    if (mm) return env.DB ? mcp(req, env, mm[1] || "") : json({error: "no database"}, 503);
    const path = url.pathname.replace(/^\/app\/api/, ""), ws = wsOf(url);
    if (!env.DB) return json({error: "no database"}, 503);
    try {
      if (req.method === "GET" && path === "/state") return json(await state(env, ws));
      if (req.method !== "POST") return json({error: "not found"}, 404);
      const text = await req.text();
      if (text.length > MAX) return json({error: "too large"}, 413);
      if (path === "/import/sheet") return json(...await sheet(JSON.parse(text || "{}").url));
      if (path === "/reset") {
        await env.DB.batch(Object.values(T).map(([t]) => env.DB.prepare(`DELETE FROM ${t} WHERE ws = ?`).bind(ws)));
        return json({ok: true});
      }
      if (path === "/sync") {
        const body = JSON.parse(text || "{}"), now = new Date().toISOString(), st = [];
        for (const [k, rows] of Object.entries(body.upserts || {})) if (T[k] && Array.isArray(rows)) rows.forEach((r, i) => r && r.id != null && st.push(upsert(env, ws, k, r, i, now)));
        for (const [k, ids] of Object.entries(body.deletes || {})) if (T[k] && Array.isArray(ids)) ids.forEach(id => st.push(env.DB.prepare(`DELETE FROM ${T[k][0]} WHERE ws = ? AND id = ?`).bind(ws, String(id))));
        if (st.length > 2000) return json({error: "too many rows"}, 413);
        for (let i = 0; i < st.length; i += 100) await env.DB.batch(st.slice(i, i + 100));
        return json({ok: true, n: st.length});
      }
      return json({error: "not found"}, 404);
    } catch (e) {
      return json({error: "failed"}, 500);
    }
  },
};
