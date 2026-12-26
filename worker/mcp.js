// samecall.ai/mcp/<token> … 判断台帳を AI アシスタントから引く MCP サーバー（デモ）
// Streamable HTTP の最小実装：POST で JSON-RPC を受けて JSON で返す（SSE は使わない）
// データは画面モックと同じ D1（ws = demo）を読み、AI の回答結果を ai_logs に書き戻す

const WS = "demo";
const VERSIONS = ["2025-06-18", "2025-03-26", "2024-11-05"];
const INSTR = [
  "Samecall は、この会社で誰がどの基準で決めたかを残した「判断台帳」です。",
  "値引き・承認・例外対応・社内ルールなど、判断が絡む質問に答える前に、必ず search_decisions で台帳を確認してください。",
  "台帳の基準の範囲内なら、基準・理由・決めた人を根拠として示して答えてください。",
  "範囲外・例外にあたる場合は、答えを出さずに「決める人」への確認が必要だと伝えてください。",
  "台帳に基準がない場合は、推測で答えずにそう伝えてください。",
  "答えたあとは report_decision で結果を書き戻してください。",
].join("\n");

// 画面モックと同じ範囲の考え方（全社の基準と、部署ごとのプロジェクト）
const GLOBAL = ["JD-0001", "JD-0009", "JD-0024", "JD-0025", "JD-0026"];
const PRJ = {"カスタマーサクセス部": "顧客対応（CS）", "営業部": "新規営業", "経理部": "決算・経費", "情報システム部": "社内IT・ヘルプデスク"};

const TOOLS = [
  {
    name: "search_decisions",
    title: "判断台帳を検索",
    description: "判断台帳から、質問に関係する基準を探す。判断が絡む質問に答える前に必ず使う。結果には基準・例外・理由・決めた人・範囲・見直し期限が入る。",
    inputSchema: {type: "object", properties: {query: {type: "string", description: "質問やキーワード（例：B物産に7%の値引き、締め後の経費）"}, limit: {type: "integer", minimum: 1, maximum: 10, description: "最大件数（既定 5）"}}, required: ["query"]},
    annotations: {readOnlyHint: true},
  },
  {
    name: "get_decision",
    title: "基準を取得",
    description: "判断台帳の基準を番号（例：JD-0001）で1件取得する。",
    inputSchema: {type: "object", properties: {id: {type: "string", description: "基準の番号（JD-0001 の形式）"}}, required: ["id"]},
    annotations: {readOnlyHint: true},
  },
  {
    name: "report_decision",
    title: "結果を書き戻す",
    description: "質問にどう対応したかを判断台帳に書き戻す。基準で答えた・範囲外で人に回した・基準がなかった、のいずれか。基準がなかった質問は、決める人が新しい論点として扱う。",
    inputSchema: {type: "object", properties: {
      question: {type: "string", description: "利用者の質問（要約でよい）"},
      outcome: {type: "string", enum: ["基準で回答", "範囲外で人に回した", "基準がなかった"]},
      decision_id: {type: "string", description: "参照した基準の番号（あれば）"},
      user_name: {type: "string", description: "質問した人の名前（分かれば）"},
    }, required: ["question", "outcome"]},
    annotations: {readOnlyHint: false, destructiveHint: false},
  },
];

const rpc = (id, result) => ({jsonrpc: "2.0", id, result});
const rpcErr = (id, code, message) => ({jsonrpc: "2.0", id, error: {code, message}});
const out = (body, status = 200) => new Response(body == null ? null : JSON.stringify(body), {status, headers: {"content-type": "application/json; charset=utf-8", "cache-control": "no-store"}});

async function rows(env, table) {
  const r = await env.DB.prepare(`SELECT data FROM ${table} WHERE ws = ? ORDER BY ord`).bind(WS).all();
  return r.results.map(x => JSON.parse(x.data));
}

async function ledger(env) {
  const [ds, hs, org] = await Promise.all([rows(env, "decisions"), rows(env, "handovers"), rows(env, "departments")]);
  const deptOf = d => d.dept || (hs.find(h => h.id === d.h) || {}).dept || "";
  const headOf = dp => ((org.find(o => o.nm === dp) || {}).head || "").split(" ")[0];
  return ds.filter(d => !d.sup && !d.pend).map(d => {
    const dept = deptOf(d), ck = d.ck || d.dt || "";
    let next = "";
    if (ck) { const t = new Date(ck.replace(/\//g, "-")); t.setMonth(t.getMonth() + 6); next = `${t.getFullYear()}/${String(t.getMonth() + 1).padStart(2, "0")}/${String(t.getDate()).padStart(2, "0")}`; }
    return {
      id: d.id, 場面: d.sc, 基準: d.rule, 例外: d.exc || "", 理由: d.why || "", 分類: d.cat || "",
      決める人: d.owner || headOf(dept) || d.dep || "", 部署: dept,
      範囲: GLOBAL.includes(d.id) ? "全社" : PRJ[dept] || "全社", 最終確認: ck, 次の見直し: next,
    };
  });
}

// 日本語向けの簡易検索：文字の2文字組（bigram）の一致数で並べる
const grams = s => { const t = String(s || "").replace(/[\s、。・「」（）()?？!！:：,，.]/g, ""), g = new Set(); for (let i = 0; i < t.length - 1; i++) g.add(t.slice(i, i + 2)); if (t.length === 1) g.add(t); return g; };
function score(q, d) {
  const qg = grams(q); let s = 0;
  const hit = (txt, w) => { const tg = grams(txt); qg.forEach(g => { if (tg.has(g)) s += w; }); };
  hit(d.場面, 3); hit(d.基準, 2); hit(d.例外, 1); hit(d.分類, 1); hit(d.理由, 1);
  return s;
}

async function call(env, name, a) {
  if (name === "search_decisions") {
    const q = String(a.query || "").slice(0, 200), n = Math.min(Math.max(parseInt(a.limit) || 5, 1), 10);
    const all = await ledger(env), sc = all.map(d => [score(q, d), d]).sort((x, y) => y[0] - x[0]), best = sc.length ? sc[0][0] : 0, hits = sc.filter(x => x[0] >= Math.max(3, best * 0.4)).slice(0, n).map(x => x[1]);
    const data = {件数: hits.length, 基準: hits, 使い方: hits.length ? "基準の範囲内なら根拠として示して答える。範囲外・例外なら答えずに決める人への確認を案内し、report_decision で「範囲外で人に回した」を書き戻す。" : "台帳に基準がない。推測で答えず、report_decision で「基準がなかった」を書き戻す。"};
    return {content: [{type: "text", text: JSON.stringify(data, null, 1)}], structuredContent: data};
  }
  if (name === "get_decision") {
    const id = String(a.id || "").toUpperCase(), d = (await ledger(env)).find(x => x.id === id);
    if (!d) return {content: [{type: "text", text: `${id} は判断台帳にありません`}], isError: true};
    return {content: [{type: "text", text: JSON.stringify(d, null, 1)}], structuredContent: d};
  }
  if (name === "report_decision") {
    const q = String(a.question || "").slice(0, 300), oc = String(a.outcome || ""), map = {"基準で回答": "判断を返した", "範囲外で人に回した": "人に回した", "基準がなかった": "台帳になし"};
    if (!q || !map[oc]) return {content: [{type: "text", text: "question と outcome（基準で回答／範囲外で人に回した／基準がなかった）が必要です"}], isError: true};
    const jst = new Date(Date.now() + 9 * 3600e3), ts = `${String(jst.getUTCMonth() + 1).padStart(2, "0")}/${String(jst.getUTCDate()).padStart(2, "0")} ${String(jst.getUTCHours()).padStart(2, "0")}:${String(jst.getUTCMinutes()).padStart(2, "0")}`;
    const did = String(a.decision_id || "").toUpperCase().slice(0, 12), user = String(a.user_name || "Claude の利用者").slice(0, 40);
    const row = [ts, "cl", user, q, map[oc], did, ""], id = `${ts}|${q}`.slice(0, 200), now = new Date().toISOString();
    await env.DB.prepare("INSERT INTO ai_logs (ws, id, ord, at, ai, user_name, question, result, decision_id, data, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT (ws, id) DO NOTHING")
      .bind(WS, id, -Math.floor(Date.now() / 1000), ts, "cl", user, q, map[oc], did, JSON.stringify(row), now).run();
    const msg = oc === "基準がなかった" ? "書き戻しました。決める人の「基準になかった質問」に入りました。" : "書き戻しました。";
    return {content: [{type: "text", text: msg}]};
  }
  return null;
}

async function handle(env, m) {
  const id = m.id ?? null;
  if (m.method === "initialize") {
    const v = m.params && VERSIONS.includes(m.params.protocolVersion) ? m.params.protocolVersion : VERSIONS[0];
    return rpc(id, {protocolVersion: v, capabilities: {tools: {listChanged: false}}, serverInfo: {name: "samecall", title: "Samecall 判断台帳", version: "0.1.0"}, instructions: INSTR});
  }
  if (m.method === "ping") return rpc(id, {});
  if (m.method === "tools/list") return rpc(id, {tools: TOOLS});
  if (m.method === "tools/call") {
    const p = m.params || {}, r = await call(env, p.name, p.arguments || {});
    return r ? rpc(id, r) : rpcErr(id, -32602, `unknown tool: ${p.name}`);
  }
  return rpcErr(id, -32601, `method not found: ${m.method}`);
}

export async function mcp(req, env, token) {
  if (!env.MCP_TOKEN) return out({error: "not configured"}, 503);
  if (token !== env.MCP_TOKEN) return out({error: "not found"}, 404);
  if (req.method === "GET" || req.method === "DELETE") return new Response(null, {status: 405, headers: {allow: "POST"}});
  if (req.method !== "POST") return out({error: "method not allowed"}, 405);
  let body;
  try { body = JSON.parse(await req.text()); } catch { return out(rpcErr(null, -32700, "parse error"), 400); }
  const list = Array.isArray(body) ? body : [body], res = [];
  for (const m of list) {
    if (!m || typeof m !== "object" || m.jsonrpc !== "2.0") { res.push(rpcErr(null, -32600, "invalid request")); continue; }
    if (m.id === undefined) continue; // 通知・レスポンスには返さない
    try { res.push(await handle(env, m)); } catch (e) { res.push(rpcErr(m.id, -32603, "internal error")); }
  }
  if (!res.length) return new Response(null, {status: 202});
  return out(Array.isArray(body) ? res : res[0]);
}
