/* 日付の選択・入力エラー・目次の現在地 */
(() => {
  const SV = d => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${d}"/></svg>`;
  const pad = n => String(n).padStart(2, "0"), fmt = d => `${d.getFullYear()}/${pad(d.getMonth() + 1)}/${pad(d.getDate())}`;
  const parse = v => { const m = /^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})$/.exec((v || "").trim()); if (!m) return null; const d = new Date(+m[1], m[2] - 1, +m[3]); return d.getMonth() === m[2] - 1 ? d : null; };
  const same = (a, b) => a && b && a.toDateString() === b.toDateString();
  let pop = null, el = null, view = null, focusD = null;
  const close = () => { if (pop) pop.remove(); pop = null; el = null; };
  function draw(keepFocus){
    const sel = parse(el.value), t = new Date(), y = view.getFullYear(), mo = view.getMonth(), first = new Date(y, mo, 1), start = new Date(y, mo, 1 - first.getDay());
    let g = "";
    for (let i = 0; i < 42; i++) { const d = new Date(start); d.setDate(start.getDate() + i);
      g += `<button type="button" data-d="${fmt(d)}" class="${d.getMonth() !== mo ? "o" : ""}${same(d, t) ? " t" : ""}" aria-selected="${same(d, sel)}" tabindex="${same(d, focusD) ? 0 : -1}" aria-label="${d.getFullYear()}年${d.getMonth() + 1}月${d.getDate()}日">${d.getDate()}</button>`; }
    pop.innerHTML = `<header><b>${y}年 ${mo + 1}月</b><button type="button" data-m="-1" aria-label="前の月">${SV("m15 18-6-6 6-6")}</button><button type="button" data-m="1" aria-label="次の月">${SV("m9 18 6-6-6-6")}</button></header>
      <div class="dpg" role="grid">${"日月火水木金土".split("").map(w => `<span>${w}</span>`).join("")}${g}</div>
      <footer><button type="button" data-k="clear">クリア</button><button type="button" data-k="today">今日</button></footer>`;
    if (keepFocus) { const b = pop.querySelector('[tabindex="0"]'); if (b) b.focus(); }
  }
  function place(){ const r = el.getBoundingClientRect(), w = 300; pop.style.top = `${r.bottom + scrollY + 6}px`; pop.style.left = `${Math.max(8, Math.min(r.left + scrollX, scrollX + innerWidth - w - 8))}px`; }
  function open(input){
    if (el === input) return; close(); el = input; const v = parse(el.value) || new Date();
    view = new Date(v.getFullYear(), v.getMonth(), 1); focusD = v;
    pop = document.createElement("div"); pop.className = "dpop"; pop.setAttribute("role", "dialog"); pop.setAttribute("aria-label", "日付を選択");
    document.body.appendChild(pop); draw(false); place();
  }
  function pick(d){ const t = el; t.value = d ? fmt(d) : ""; t.dispatchEvent(new Event("input", {bubbles:true})); t.dispatchEvent(new Event("change", {bubbles:true})); close(); t.focus(); }
  function enhance(root){
    root.querySelectorAll('input[type="date"]').forEach(i => { i.type = "text"; i.classList.add("dp"); i.placeholder = "YYYY/MM/DD"; i.autocomplete = "off"; i.inputMode = "numeric"; if (i.value) i.value = i.value.replace(/-/g, "/"); });
  }
  new MutationObserver(ms => { ms.forEach(m => m.addedNodes.forEach(n => n.nodeType === 1 && enhance(n))); if (el && !el.isConnected) close(); }).observe(document.body, {childList:true, subtree:true});
  enhance(document.body);
  document.addEventListener("focusin", e => { if (e.target.classList && e.target.classList.contains("dp")) open(e.target); });
  document.addEventListener("mousedown", e => { if (pop && !pop.contains(e.target) && e.target !== el) close(); });
  document.addEventListener("click", e => { if (!pop || !pop.contains(e.target)) { if (e.target.classList && e.target.classList.contains("dp")) open(e.target); return; }
    const b = e.target.closest("button"); if (!b) return;
    if (b.dataset.m) { view.setMonth(view.getMonth() + +b.dataset.m); focusD = new Date(view); draw(false); }
    else if (b.dataset.d) pick(parse(b.dataset.d));
    else if (b.dataset.k === "today") pick(new Date());
    else if (b.dataset.k === "clear") pick(null);
  });
  document.addEventListener("keydown", e => {
    if (!pop) return;
    if (e.key === "Escape") { const t = el; close(); t.focus(); return; }
    if (e.target === el && e.key === "ArrowDown") { e.preventDefault(); draw(true); return; }
    if (!pop.contains(e.target) || !e.target.dataset.d) return;
    const mv = {ArrowLeft:-1, ArrowRight:1, ArrowUp:-7, ArrowDown:7}[e.key];
    if (mv) { e.preventDefault(); focusD = parse(e.target.dataset.d); focusD.setDate(focusD.getDate() + mv); if (focusD.getMonth() !== view.getMonth()) view = new Date(focusD.getFullYear(), focusD.getMonth(), 1); draw(true); }
  });
  document.addEventListener("input", e => { if (el === e.target) { const d = parse(el.value); if (d) { view = new Date(d.getFullYear(), d.getMonth(), 1); focusD = d; draw(false); } } });
  addEventListener("resize", () => pop && place());
  document.addEventListener("focusout", e => { const t = e.target; if (t.classList && t.classList.contains("dp")) { const d = parse(t.value); if (d) t.value = fmt(d); } });

  /* 入力エラー：ブラウザの吹き出しではなく、欄の下に表示 */
  let firstErr = null;
  const msg = i => i.validity.valueMissing ? "入力してください" : i.validity.typeMismatch && i.type === "email" ? "メールアドレスの形式で入力してください" : "入力内容を確認してください";
  document.addEventListener("invalid", e => {
    e.preventDefault(); const i = e.target; i.classList.add("is-err"); i.setAttribute("aria-invalid", "true");
    let p = i.nextElementSibling; if (!p || !p.classList.contains("ferr")) { p = document.createElement("p"); p.className = "ferr"; i.after(p); }
    p.textContent = msg(i); if (!firstErr) { firstErr = i; queueMicrotask(() => { firstErr.focus(); firstErr = null; }); }
  }, true);
  const clr = e => { const i = e.target; if (!i.classList || !i.classList.contains("is-err") || !i.checkValidity()) return; i.classList.remove("is-err"); i.removeAttribute("aria-invalid"); const p = i.nextElementSibling; if (p && p.classList.contains("ferr")) p.remove(); };
  document.addEventListener("input", clr); document.addEventListener("change", clr);

  /* 引き継ぎ書：目次の現在地 */
  let tk = 0;
  addEventListener("scroll", () => { if (tk) return; tk = requestAnimationFrame(() => { tk = 0; const toc = document.querySelector(".dtoc"); if (!toc) return;
    let curId = null; document.querySelectorAll(".doc [id^='ds-']").forEach(s => { if (s.getBoundingClientRect().top < 140) curId = s.id; });
    curId = curId || "ds-0"; toc.querySelectorAll("button").forEach(b => b.setAttribute("aria-current", b.dataset.t === curId)); }); }, {passive:true});
})();
