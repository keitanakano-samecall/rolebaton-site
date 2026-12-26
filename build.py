"""Rolebaton 公開サイトのビルド。
python3 build.py  →  dist/ に公開用一式を作る（元は src/index.html と spot.html）
設定は config.json（ドメイン・フォーム送信先・会社情報・SNS）。"""
import html, json, os, re, shutil, sys

R = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(R, "src")
cfg = json.load(open(os.path.join(R, "config.json")))
P = cfg.get("path_prefix", "")  # 例 "/rolebaton"：samecall.ai/rolebaton 配下で配信
BASE = "https://" + cfg["domain"] + P
E = html.escape


def sub1(s, old, new, n=1):
    c = s.count(old)
    if c != n:
        sys.exit(f"置換対象の数が合いません（{c}≠{n}）: {old[:60]}")
    return s.replace(old, new)


def head_meta(title, desc, path):
    m = f'''<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{BASE}{path}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Rolebaton"><meta property="og:locale" content="ja_JP">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{BASE}{path}"><meta property="og:image" content="{BASE}/ogp.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon-32.png" sizes="32x32"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#032D60">'''
    if cfg.get("cf_analytics_token"):
        m += f'''\n<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token":"{cfg["cf_analytics_token"]}"}}'></script>'''
    return m


def common(s):
    """両ページ共通：Claude用メタの削除、SNS、フッター、会社概要"""
    s = re.sub(r'<meta name="claude:[^>]*>\n', "", s)
    s = re.sub(r"<title>.*?</title>\n", "", s, count=1)
    sns = re.search(r'<div class="sns".*?</a></div>', s, re.S)
    if sns:
        links = []
        if cfg.get("x_url"):
            links.append(re.search(r'<a href="https://x.com/rolebaton".*?</a>', sns.group(0), re.S).group(0).replace("https://x.com/rolebaton", E(cfg["x_url"])))
        if cfg.get("note_url"):
            links.append(re.search(r'<a href="https://note.com/rolebaton".*?</a>', sns.group(0), re.S).group(0).replace("https://note.com/rolebaton", E(cfg["note_url"])))
        s = s.replace(sns.group(0), ('<div class="sns" aria-label="Rolebaton 公式アカウント"><span class="snsl">公式アカウント</span>' + "".join(links) + "</div>") if links else "")
    s = sub1(s, '<li><a href="#contact">お問い合わせ</a></li></ul>', '<li><a href="/contact">お問い合わせ</a></li><li><a href="/privacy">個人情報の取り扱い</a></li></ul>')
    s = sub1(s, '<small>© Rolebaton</small>', f'<small>© 2026 {E(cfg["copyright"])}</small>')
    s = sub1(s, '<a class="btn sm" href="#contact">お問い合わせ</a>', '<a class="btn sm" href="/contact">お問い合わせ</a>')
    return theme(s)


# ---------- 見た目：スイスグリッド＋動き（文言・構成は変えない） ----------
THEME_CSS = """
/* theme: swiss grid + motion */
:root{--fp:"Inter Tight","Noto Sans JP",sans-serif;--ink:#111;--pale:#F2F4F7;--sh:none}
body{letter-spacing:.02em}
h1,h2,h3{color:#111;letter-spacing:-.01em}
.btn{border-radius:0;border-width:1px}
.btn.ol{background:transparent;color:#111;border-color:#111}
.btn.ol:hover{background:#111;color:#fff;border-color:#111}
.hd{box-shadow:none;border-bottom:1px solid #111}
.hd .acts .btn{background:#111;border-color:#111}.hd .acts .btn:hover{background:var(--blue);border-color:var(--blue)}
.cnav>a,.cnav .dd>a{border-radius:0}
.ico{border-radius:0}
.cnav .menu a,.corebar,.ec,.faq details,.flow div,.fx div,.scn div,.gap,.lgs span,.mc,.mc .mi,.menu ul,.mod,.mx,.plan,.pop,.rb,.rcard,.sg>div,.src,.two div,.ui,.vis,.wall span,.chk,.co{border-radius:2px}
.ec,.mod,.rcard,.ui,.plan,.co{box-shadow:none;border:1px solid #D5D9E0}
.ui{box-shadow:0 1px 0 #D5D9E0}
.vis{background:#F2F4F7}.mdl.t .vis{background:#EDF6F4}.mdl.v .vis{background:#F3F0FB}
.corebar{background:#032D60}
.ttl{justify-items:start;text-align:left;border-top:2px solid #111;padding-top:28px}
.ttl h2{font-size:clamp(1.9rem,3.8vw,3rem);letter-spacing:-.02em}
.land,.hero .bt{display:none}
.hero,.sh{position:relative;overflow:clip;background:#fff}
.hero{padding:clamp(56px,8vw,112px) 0 clamp(24px,3vw,40px)}
.hero .hg{grid-template-columns:minmax(0,1fr)}
.hero h1{font-size:clamp(2.3rem,7.2vw,5.8rem);line-height:1.12;letter-spacing:-.03em}
.hero .ld{max-width:36em}
.hero h1,.sh h1{animation:thRise 1s cubic-bezier(.2,.7,.2,1) both}
.hero .ld,.sh .ld{animation:thRise 1s cubic-bezier(.2,.7,.2,1) .15s both}
.hero .btns,.sh .btns{animation:thRise 1s cubic-bezier(.2,.7,.2,1) .3s both}
.sh .tag{border-radius:0;box-shadow:none;border:1px solid #111}
.bgb{position:absolute;right:-14vw;top:-6vw;width:min(64vw,780px);aspect-ratio:760/420;pointer-events:none;z-index:0}
.bgb i{position:absolute;left:0;top:19%;width:95%;height:26%;border-radius:999px;background:#EAF2FB;animation:thA 9s ease-in-out infinite alternate}
.bgb i+i{left:8%;top:55%;background:#D6E8FA;animation-name:thB}
.hg,.shg,.cta .w{position:relative;z-index:2}
.cta{background:#032D60;padding:clamp(72px,9vw,112px) 0}
.cta .bgb{right:-6vw;top:-30%;width:min(48vw,560px)}
.cta .bgb i{background:#0A3F7E}.cta .bgb i+i{background:#0B4E9A}
.cta .btn{border-radius:0}
.stp li{border-radius:0;border-top-width:2px}
.stp small{font-size:.8rem}
.sh h1{font-size:clamp(2.2rem,5vw,3.8rem);letter-spacing:-.02em}
.pop{border-radius:2px}
.cpg .card{border-radius:2px;box-shadow:none;border:1px solid #D5D9E0}
.cpg .chs label{border-radius:2px}
.cpg .fm input[type],.cpg .fm textarea{border-radius:2px}
.ui .ng{animation:thFlag 4s ease-in-out infinite}
.ui tr+tr .ng{animation-delay:.6s}
@keyframes thRise{from{opacity:0;transform:translateY(32px)}to{opacity:1;transform:none}}
@keyframes thGrow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes thA{from{transform:translate(-8%,7%) rotate(-35deg)}to{transform:translate(8%,-7%) rotate(-35deg)}}
@keyframes thB{from{transform:translate(-5%,5%) rotate(-35deg)}to{transform:translate(11%,-10%) rotate(-35deg)}}
@keyframes thFlag{0%,55%,100%{background:transparent}65%,85%{background:#FFEDD5}}
.js .thr{opacity:0;transform:translateY(28px);transition:opacity .9s cubic-bezier(.2,.7,.2,1),transform .9s cubic-bezier(.2,.7,.2,1)}
.js .thr.in{opacity:1;transform:none}
@media (prefers-reduced-motion: reduce){*,*::before,*::after{animation:none!important;transition:none!important}.js .thr{opacity:1;transform:none}}
"""
THEME_JS = """<script>(()=>{if(matchMedia("(prefers-reduced-motion: reduce)").matches||!("IntersectionObserver"in window))return;document.documentElement.classList.add("js");const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add("in");io.unobserve(e.target)}}),{rootMargin:"0px 0px -8% 0px"});document.querySelectorAll(".sec .w>*").forEach(el=>{const k=[...el.children],cs=getComputedStyle(el);const grid=cs.display==="grid"&&cs.gridTemplateColumns.split(" ").length>1&&k.length>1;(grid?k:[el]).forEach((x,i)=>{x.classList.add("thr");x.style.transitionDelay=(grid?Math.min(i,5)*.1:0)+"s";io.observe(x)})})})();</script>"""
BGB = '<div class="bgb" aria-hidden="true"><i></i><i></i></div>'


def theme(s):
    s = re.sub(r'<svg class="land".*?</svg>', "", s, flags=re.S)
    s = sub1(s, "</style>", THEME_CSS + "</style>")
    for tag in ('<section class="hero">', '<section class="sh">', '<section class="cta" id="contact">'):
        if tag in s:
            s = sub1(s, tag, tag + BGB)
    s = sub1(s, "</footer>", "</footer>\n" + THEME_JS)
    return s


# ---------- トップ ----------
idx = open(os.path.join(SRC, "index.html")).read()
idx = common(idx)
idx = sub1(idx, "<head>\n", "<head>\n" + head_meta(
    "Rolebaton｜判断がそろうと、チームは強くなる。",
    "顧客との約束や日々の判断を、理由と決めた人つきで記録。担当が替わっても、AIに任せても、同じ基準で動けるチームになります。急ぎの引き継ぎは、前任者1名分から最短5営業日で。",
    "/") + "\n")
idx = sub1(idx, '<a class="btn" href="#contact">資料請求</a><a class="btn ol" href="#contact">お問い合わせ</a>',
           '<a class="btn" href="/contact?type=doc">資料請求</a><a class="btn ol" href="/contact">お問い合わせ</a>')
idx = sub1(idx, '<a class="btn" href="mailto:keita.nakano@rolebaton.com">資料請求</a><a class="btn ol" href="mailto:keita.nakano@rolebaton.com">お問い合わせ</a>',
           '<a class="btn" href="/contact?type=doc">資料請求</a><a class="btn ol" href="/contact">お問い合わせ</a>')
idx = sub1(idx, "    <dt>所在地</dt><dd>未定</dd>\n", "")
idx = sub1(idx, "<dt>会社名</dt><dd>Rolebaton（創業準備中）</dd>", f"<dt>会社名</dt><dd>{E(cfg['company'])}</dd>")
idx = sub1(idx, '<dd>判断レコード基盤「Rolebaton」の提供<br>文脈の引き継ぎ／技術の引き継ぎ／AIへの引き継ぎ</dd>', '<dd>「Rolebaton」の企画・開発・提供</dd>')
idx = sub1(idx, '<dd><a href="mailto:keita.nakano@rolebaton.com">keita.nakano@rolebaton.com</a></dd>', '<dd><a href="/contact">お問い合わせフォーム</a></dd>')
idx = idx.replace('href="spot.html"', 'href="/spot"')
if "mailto:" in idx or "未定" in idx:
    sys.exit("index にメールアドレスか未定の記載が残っています")

# ---------- スポット ----------
spot = open(os.path.join(SRC, "spot.html")).read()
spot = common(spot)
spot = sub1(spot, "{{WORKFLOW}}", open(os.path.join(SRC, "workflow.html")).read())
spot = sub1(spot, "<head>\n", "<head>\n" + head_meta(
    "tsugu｜引き継ぎ書作成サービス ― 引き継ぎ書に書けないことまで、引き継ぎ書よりも簡単に。",
    "退職・担当替えする前任者1名分から、最短5営業日で。約束と判断をまとめた引き継ぎ書をお渡しします。10万円〜／前任者1名分。",
    "/tsugu") + "\n")
spot = sub1(spot, '<a class="btn" href="#contact">スポットで依頼する</a>', '<a class="btn" href="/contact?type=spot">スポットで依頼する</a>')
spot = re.sub(r'href="mailto:keita\.nakano@rolebaton\.com\?subject=[^"]*"', 'href="/contact?type=spot"', spot)
spot = spot.replace('href="samecall.html', 'href="/samecall').replace('href="index.html#', 'href="/#').replace('href="index.html"', 'href="/"')
if "mailto:" in spot or "index.html" in spot:
    sys.exit("spot に古いリンクが残っています")

# ---------- Samecall（SaaS） ----------
sc = open(os.path.join(SRC, "samecall.html")).read()
sc = common(sc)
sc = sub1(sc, "<head>\n", "<head>\n" + head_meta(
    "Samecall｜判断ナレッジ管理 ― AIの答えも、人の答えも、ひとつの基準に。",
    "人とAIのやり取りから判断を集め、食い違いを一つの基準に。決めた人と理由つきの判断台帳で、人もAIもいつも同じ基準で仕事を進め、外れた回答は顧客に届く前に止めます。",
    "/samecall") + "\n")
if "mailto:" in sc or "index.html" in sc:
    sys.exit("samecall に古いリンクが残っています")


# ---------- 共通部品（お問い合わせ・個人情報ページ用） ----------
style = re.search(r"<style>.*?</style>", idx, re.S).group(0)
fonts = "\n".join(re.findall(r'<link rel="(?:preconnect|stylesheet)"[^>]*>', idx))
header = re.search(r'<header class="hd".*?</header>', idx, re.S).group(0).replace('href="#', 'href="/#').replace('href="/#top"', 'href="/"')
header = re.sub(r'<nav class="cnav".*?</nav>\n?', "", header, flags=re.S)
footer = re.search(r"<footer>.*?</footer>", idx, re.S).group(0).replace('href="#', 'href="/#').replace('href="/#top"', 'href="/"')

SUB_CSS = """<style>
[hidden]{display:none!important}
.cpg{background:var(--pale);padding-block:clamp(48px,7vw,88px) clamp(72px,9vw,120px)}
.cpg .w{max-width:820px}
.cpg h1{font-size:clamp(1.7rem,3.2vw,2.3rem);margin-bottom:12px}
.cpg .lead{color:var(--muted);margin-bottom:28px;font-size:1rem;font-weight:400}
.card{background:var(--white);border-radius:24px;box-shadow:var(--sh);padding:clamp(24px,4vw,44px)}
.fm{display:grid;gap:22px}
.fm label,.fm legend{display:block;font-weight:700;color:var(--navy);font-size:.95rem;margin-bottom:8px}
.fm .rq{display:inline-block;margin-left:8px;padding:0 8px;border-radius:4px;background:var(--red);color:#fff;font-size:.7rem;line-height:1.7;vertical-align:2px}
.fm .op{display:inline-block;margin-left:8px;padding:0 8px;border-radius:4px;background:var(--line);color:var(--muted);font-size:.7rem;line-height:1.7;vertical-align:2px}
.fm input[type=text],.fm input[type=email],.fm input[type=tel],.fm textarea{width:100%;font:inherit;font-size:1rem;color:var(--ink);padding:12px 14px;border:1.5px solid #C9D3DF;border-radius:10px;background:#fff}
.fm textarea{min-height:160px;resize:vertical}
.fm input:focus,.fm textarea:focus{outline:none;border-color:var(--blue);box-shadow:0 0 0 3px rgba(1,118,211,.18)}
.fm fieldset{border:0;margin:0;padding:0}
.chs{display:flex;flex-wrap:wrap;gap:10px}
.chs label{margin:0;display:inline-flex;align-items:center;gap:8px;padding:10px 16px;border:1.5px solid #C9D3DF;border-radius:99px;font-weight:700;color:var(--ink);cursor:pointer;font-size:.92rem}
.chs input{accent-color:var(--blue);margin:0}
.chs label:has(input:checked){border-color:var(--blue);background:var(--sky);color:var(--blue2)}
.cf2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px}
@media(max-width:640px){.cf2{grid-template-columns:minmax(0,1fr)}}
.agree{display:flex;gap:10px;align-items:flex-start;font-weight:400!important;color:var(--text)!important}
.agree input{margin-top:6px;accent-color:var(--blue)}
.fm .err{color:var(--red);font-size:.85rem;margin-top:6px}
.fm .btn{justify-self:center;min-width:240px}
.fm .btn[disabled]{opacity:.6;cursor:wait}
.hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.done{text-align:center;display:grid;gap:12px;justify-items:center;padding:24px 0}
.done h2{font-size:1.5rem}
.msg{padding:14px 16px;border-radius:10px;background:#FDECEA;color:var(--red);font-size:.92rem}
.doc h2{font-size:1.15rem;margin:36px 0 8px}
.doc ol,.doc ul{padding-left:1.4em;margin:0}
.doc p{margin:0 0 8px}
.doc .date{color:var(--muted);font-size:.9rem}
</style>"""


def subpage(title, desc, path, body, noindex=False, script="", wide=False):
    return f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{head_meta(title, desc, path)}
{'<meta name="robots" content="noindex">' if noindex else ''}
{fonts}
{style}
{SUB_CSS}
</head>
<body>
{header}
<main class="cpg{' wd' if wide else ''}"><div class="w">
{body}
</div></main>
{footer}
{script}
</body>
</html>
'''


CONTACT = '''<div class="pgh"><h1 class="hd2"><span>CONTACT</span>お問い合わせ・資料請求</h1></div>
<div class="pg2">
<div class="pg-side">
  <p class="pg-cp">資料請求、引き継ぎのご依頼、PoCのご相談など、お気軽にお問い合わせください。</p>
  <p class="pg-tx">内容を確認のうえ、担当者よりメールでご連絡します。</p>
  <ul class="pg-ln">
    <li><a href="/tsugu"><b>tsugu｜引き継ぎ書作成</b><small>前任者1名分から、最短5営業日</small><i></i></a></li>
    <li><a href="/samecall"><b>Samecall｜判断ナレッジ管理</b><small>1部署・6週間の有償PoC</small><i></i></a></li>
  </ul>
</div>
<div class="card pg-fm">
<form class="fm" id="fm" novalidate>
  <fieldset><legend>ご用件<span class="rq">必須</span></legend>
    <div class="chs">
      <label><input type="radio" name="kind" value="資料請求">資料請求</label>
      <label><input type="radio" name="kind" value="スポットの依頼">スポットの依頼</label>
      <label><input type="radio" name="kind" value="継続プランの相談">継続プランの相談</label>
      <label><input type="radio" name="kind" value="PoCの相談">PoCの相談</label>
      <label><input type="radio" name="kind" value="その他">その他</label>
    </div>
  </fieldset>
  <div class="cf2">
    <div><label for="company">会社名<span class="rq">必須</span></label><input type="text" id="company" name="company" autocomplete="organization" maxlength="100" required></div>
    <div><label for="name">お名前<span class="rq">必須</span></label><input type="text" id="name" name="name" autocomplete="name" maxlength="60" required></div>
  </div>
  <div class="cf2">
    <div><label for="email">メールアドレス<span class="rq">必須</span></label><input type="email" id="email" name="email" autocomplete="email" maxlength="120" required></div>
    <div><label for="tel">電話番号<span class="op">任意</span></label><input type="tel" id="tel" name="tel" autocomplete="tel" maxlength="20"></div>
  </div>
  <div><label for="message">お問い合わせ内容<span class="op">任意</span></label><textarea id="message" name="message" maxlength="2000"></textarea></div>
  <div class="hp" aria-hidden="true"><label for="website">website</label><input type="text" id="website" name="website" tabindex="-1" autocomplete="off"></div>
  <label class="agree"><input type="checkbox" id="agree" required><span><a href="/privacy" target="_blank" rel="noopener">個人情報の取り扱い</a>に同意する</span></label>
  <div class="msg" id="msg" hidden></div>
  <button class="btn" type="submit" id="send">送信する</button>
</form>
<div class="done" id="done" hidden><h2>送信しました</h2><p>担当者よりメールでご連絡します。</p><a class="btn ol" href="/">トップへ戻る</a></div>
</div>
</div>'''

POC = '''<div class="pgh"><h1 class="hd2"><span>PoC</span>Samecall 有償PoC</h1></div>
<div class="pg2 pg-poc">
<div class="pg-side">
  <p class="pg-cp">1部署・6週間で、判断をそろえてAIに渡すところまでを、実際の業務で試します。</p>
  <p class="pg-tx">効果は、AIの利用量ではなく、見直しと食い違いがどれだけ減ったかで、前後を比べてお示しします。</p>
</div>
<div>
<h2 class="pg-h2">進め方</h2>
<dl class="pg-rows">
  <div><dt>STEP 1<small>第1週</small></dt><dd><b>測って、決める</b><p>対象の業務と論点を決め、いまの確認工数と食い違いの件数を測ります。</p></dd></div>
  <div><dt>STEP 2<small>第2〜3週</small></dt><dd><b>見つけて、そろえる</b><p>過去のやり取りから食い違いと1人に偏った判断を洗い出し、決める人が基準を確定します。</p></dd></div>
  <div><dt>STEP 3<small>第4〜5週</small></dt><dd><b>渡して、見張る</b><p>任せる範囲と止める条件を決めてAIに渡し、送信前チェックを実際の業務で動かします。</p></dd></div>
  <div><dt>STEP 4<small>第6週</small></dt><dd><b>比べて、判断する</b><p>第1週と第6週を比べたレポートをもとに、本導入するか・どの部署に広げるかを一緒に判断します。</p></dd></div>
</dl>
<h2 class="pg-h2">PoCで測ること</h2>
<dl class="pg-rows">
  <div><dt>確認工数</dt><dd><p>AIや担当者の回答を、人が見直している時間（1件あたり）</p></dd></div>
  <div><dt>食い違いの件数</dt><dd><p>同じ論点で答えが割れた件数と、送信前に止めた件数</p></dd></div>
  <div><dt>AIに任せられる範囲</dt><dd><p>判断台帳に基準がある論点の割合</p></dd></div>
  <div><dt>判断の残り方</dt><dd><p>決めた人・理由・見直し期限が残っている論点の数</p></dd></div>
</dl>
<h2 class="pg-h2">料金と体制</h2>
<dl class="pg-rows">
  <div><dt>料金</dt><dd><p>お見積り（1部署・6週間）。対象の業務とツールをうかがってお出しします。</p></dd></div>
  <div><dt>お渡しするもの</dt><dd><ul><li>食い違いの一覧と、最初の判断台帳</li><li>AIに任せる範囲と止める条件</li><li>確認工数・食い違い件数の前後比較レポート</li></ul></dd></div>
  <div><dt>ご負担</dt><dd><p>責任者の方は週30分の定例、決める人は週2回・30分ほどの確認です。ほかに、対象ツールの閲覧権限の設定（またはやり取りのエクスポート）をお願いします。現場の方の業務は変わりません。</p></dd></div>
</dl>
</div>
</div>
<div class="pg-fmw" id="form">
<h2 class="pg-h2">PoCのご相談</h2>
<p class="pg-tx">対象にしたい業務や、いまお使いのツールをお書きください。担当者よりメールでご連絡します。</p>
<div class="card pg-fm">
<form class="fm" id="fm" novalidate>
  <fieldset><legend>ご用件<span class="rq">必須</span></legend>
    <div class="chs">
      <label><input type="radio" name="kind" value="資料請求">資料請求</label>
      <label><input type="radio" name="kind" value="スポットの依頼">スポットの依頼</label>
      <label><input type="radio" name="kind" value="継続プランの相談">継続プランの相談</label>
      <label><input type="radio" name="kind" value="PoCの相談" checked>PoCの相談</label>
      <label><input type="radio" name="kind" value="その他">その他</label>
    </div>
  </fieldset>
  <div class="cf2">
    <div><label for="company">会社名<span class="rq">必須</span></label><input type="text" id="company" name="company" autocomplete="organization" maxlength="100" required></div>
    <div><label for="name">お名前<span class="rq">必須</span></label><input type="text" id="name" name="name" autocomplete="name" maxlength="60" required></div>
  </div>
  <div class="cf2">
    <div><label for="email">メールアドレス<span class="rq">必須</span></label><input type="email" id="email" name="email" autocomplete="email" maxlength="120" required></div>
    <div><label for="tel">電話番号<span class="op">任意</span></label><input type="tel" id="tel" name="tel" autocomplete="tel" maxlength="20"></div>
  </div>
  <div><label for="message">お問い合わせ内容<span class="op">任意</span></label><textarea id="message" name="message" maxlength="2000"></textarea></div>
  <div class="hp" aria-hidden="true"><label for="website">website</label><input type="text" id="website" name="website" tabindex="-1" autocomplete="off"></div>
  <label class="agree"><input type="checkbox" id="agree" required><span><a href="/privacy" target="_blank" rel="noopener">個人情報の取り扱い</a>に同意する</span></label>
  <div class="msg" id="msg" hidden></div>
  <button class="btn" type="submit" id="send">送信する</button>
</form>
<div class="done" id="done" hidden><h2>送信しました</h2><p>担当者よりメールでご連絡します。</p><a class="btn ol" href="/">トップへ戻る</a></div>
</div>
</div>'''

CONTACT_JS = '''<script>
(() => {
  const ENDPOINT = __EP__;
  const f = document.getElementById("fm"), msg = document.getElementById("msg"), btn = document.getElementById("send");
  const T = {doc: "資料請求", spot: "スポットの依頼", plan: "継続プランの相談", poc: "PoCの相談"};
  const t = T[new URLSearchParams(location.search).get("type")];
  if (t) f.querySelector(`input[value="${t}"]`).checked = true;
  const err = (el, text) => {
    const box = el.closest("fieldset,div,label"); let e = box.querySelector(".err");
    if (!text) { if (e) e.remove(); el.removeAttribute("aria-invalid"); return; }
    if (!e) { e = document.createElement("p"); e.className = "err"; box.appendChild(e); }
    e.textContent = text; el.setAttribute("aria-invalid", "true");
  };
  f.addEventListener("submit", async ev => {
    ev.preventDefault(); msg.hidden = true;
    const kind = f.querySelector('input[name=kind]:checked');
    const checks = [
      [f.querySelector('input[name=kind]'), kind ? "" : "ご用件を選んでください"],
      [f.company, f.company.value.trim() ? "" : "会社名を入力してください"],
      [f.name, f.name.value.trim() ? "" : "お名前を入力してください"],
      [f.email, /^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/.test(f.email.value.trim()) ? "" : "メールアドレスを正しく入力してください"],
      [f.querySelector("#agree"), f.querySelector("#agree").checked ? "" : "同意が必要です"],
    ];
    checks.forEach(([el, m]) => err(el, m));
    const bad = checks.find(([, m]) => m);
    if (bad) { bad[0].focus(); return; }
    if (f.website.value) return;
    if (!ENDPOINT) { msg.textContent = "現在フォームを準備中です。しばらくしてから、もう一度お試しください。"; msg.hidden = false; return; }
    btn.disabled = true; btn.textContent = "送信中…";
    const data = new URLSearchParams({kind: kind.value, company: f.company.value.trim(), name: f.name.value.trim(),
      email: f.email.value.trim(), tel: f.tel.value.trim(), message: f.message.value.trim(), page: (location.hostname + " " + document.referrer).slice(0, 200)});
    try {
      await fetch(ENDPOINT, {method: "POST", mode: "no-cors", body: data});
      f.hidden = true; document.getElementById("done").hidden = false; scrollTo({top: 0});
    } catch (e) {
      msg.textContent = "送信できませんでした。通信環境をご確認のうえ、もう一度お試しください。"; msg.hidden = false;
      btn.disabled = false; btn.textContent = "送信する";
    }
  });
})();
</script>'''.replace("__EP__", json.dumps(cfg.get("form_endpoint", "")))

PRIVACY = f'''<div class="card doc">
<h1>個人情報の取り扱い</h1>
<p class="date">制定日：{E(cfg["privacy_date"])}</p>
<p>{E(cfg["company"])}（以下「当社」）は、本サイトでお預かりする個人情報を、次のとおり取り扱います。</p>
<h2>1. 取得する情報</h2>
<p>お問い合わせフォームで、会社名・お名前・メールアドレス・電話番号・ご用件・お問い合わせ内容をお預かりします。</p>
<h2>2. 利用目的</h2>
<ol><li>お問い合わせへの回答、資料の送付</li><li>サービスのご提案・お見積り・日程の調整</li><li>サービスの改善（個人を特定しない形での集計に限ります）</li></ol>
<p>上記の目的以外には利用しません。</p>
<h2>3. 第三者への提供</h2>
<p>法令にもとづく場合を除き、ご本人の同意なく第三者へ提供しません。</p>
<h2>4. 取り扱いの委託</h2>
<p>お問い合わせ内容の保管・通知と本サイトの運営のため、外部のクラウドサービス（Google、Cloudflare）を利用します。委託先は適切に選び、必要な監督を行います。</p>
<h2>5. アクセス解析</h2>
<p>本サイトでは、Cookieを使わないアクセス解析（Cloudflare Web Analytics）で、閲覧ページ数などを個人を特定しない形で集計しています。</p>
<h2>6. 安全管理</h2>
<p>お預かりした個人情報は、閲覧できる人を限定し、漏えい・紛失・改ざんを防ぐための措置を講じて管理します。</p>
<h2>7. 開示・訂正・削除のご請求</h2>
<p>ご本人からの開示・訂正・利用停止・削除のご請求には、ご本人であることを確認したうえで、法令に従い対応します。<a href="/contact">お問い合わせフォーム</a>からご連絡ください。</p>
<h2>8. サービスでお預かりするデータ</h2>
<p>サービスの提供にあたりお預かりする業務データは、ご契約時に合意する目的と範囲に従って取り扱います。本方針とは別に、契約書の定めが優先します。</p>
<h2>9. 事業者</h2>
<p>{E(cfg["company"])}　代表 {E(cfg["representative"])}</p>
<h2>10. 改定</h2>
<p>本方針は、必要に応じて改定することがあります。改定後の内容は本ページに掲載した時点から効力を持ちます。</p>
</div>'''

NOTFOUND = '''<div class="card done"><h1>ページが見つかりません</h1><p>URLが変更されたか、削除された可能性があります。</p><a class="btn" href="/">トップへ</a></div>'''

# ---------- 書き出し ----------
OUT = os.path.join(R, "dist")
shutil.rmtree(OUT, ignore_errors=True)
D = os.path.join(OUT, P.strip("/")) if P else OUT
os.makedirs(D)


def prefix(text):
    """ルート相対のリンク・画像を P 配下に付け替える"""
    if not P or "<" not in text:
        return text
    text = re.sub(r'((?:href|src|poster|action)=")/(?!/)', r"\1" + P + "/", text)
    text = text.replace(f'{BASE}/"', f'{BASE}"').replace(f'{BASE}/<', f'{BASE}<')
    return text.replace(f'"{P}/"', f'"{P}"').replace(f'"{P}/#', f'"{P}#').replace(f'"{P}/?', f'"{P}?')


CORP_SVG = open(os.path.join(SRC, "samecall-logo.svg")).read().replace("<svg ", '<svg class="cbl" aria-hidden="true" ', 1)
G = f'https://{cfg["domain"]}'
# グローバルナビ（メガメニュー）。samecall-site の src/nav.* と同じ内容
_rd = lambda n: open(os.path.join(SRC, n)).read()
CORP = (_rd("corp-nav.html").replace("{{G}}", G).replace("{{MODS}}", " st").replace("{{WM}}", CORP_SVG)
        + "\n<style>" + _rd("corp-nav.css") + _rd("refine.css") + ".hd{display:none!important}</style>\n" + _rd("corp-nav.js.html") + "\n")


WM_WHITE = CORP_SVG.replace('class="cbl"', 'class="cbl fwm"')
PALETTE = {"#032D60": "#15181E", "#0176D3": "#2D5B88", "#014486": "#1F4469", "#EAF5FE": "#E8EFF6", "#F3F8FD": "#F3F5F8",
           "#9FCBF2": "#8FB3D9", "#0A3F7E": "#1E222B", "#0B4E9A": "#2A3A4E", "#EAF2FB": "#EEF2F6", "#D6E8FA": "#DFE8F1"}


def brand(text, name):
    """Rolebaton の表記をすべて Samecall に。ロゴは会社ロゴ、色は Samecall の配色"""
    label = {"tsugu.html": "tsugu", "samecall.html": "Samecall"}.get(name, "サービス紹介")
    logo = re.compile(r'<a class="logo" href="([^"]*)"><svg.*?</svg>Rolebaton</a>', re.S)
    text = logo.sub(lambda m: f'<a class="logo sl" href="{m.group(1)}">{label}</a>', text, count=1)
    text = logo.sub(lambda m: f'<a class="logo" href="https://{cfg["domain"]}/" aria-label="Samecall トップ">{WM_WHITE}</a><p class="ftag">判断基準を見える化し、<br><span style="display:inline-block">人を「その人でなくてもいい仕事」から</span><span style="display:inline-block">解き放つ。</span></p>', text)
    text = text.replace("「Rolebaton」の企画・開発・提供", "引き継ぎ書作成サービス「tsugu」の開発・提供<br>判断ナレッジ管理「Samecall」の開発・提供")
    text = text.replace("Rolebaton", "Samecall")
    for a, z in PALETTE.items():
        text = re.sub(a, z, text, flags=re.I)
    if name in ("tsugu.html", "samecall.html"):
        text = text.replace('aria-controls="gx-p1">', 'aria-controls="gx-p1" aria-current="true">', 1)
    return text.replace("</style>", ".hd .logo.sl{font:700 1rem var(--fh,inherit);color:#15181E;letter-spacing:.02em}.fwm{height:22px;color:#fff}footer .logo{display:inline-flex}.ftag{margin:14px 0 0;color:#fff;font-size:.95rem;font-weight:700;letter-spacing:.04em}</style>", 1)


def corp(text):
    """左上は会社ロゴ（samecall.ai へ）。Rolebaton のヘッダーはその一段下"""
    return text.replace('<header class="hd"', CORP + '<header class="hd"', 1)


# フッターの列は会社サイト（samecall-site）と同じ並び
FOOT_COLS = (f'<div><h4>会社</h4><ul><li><a href="{G}/#solution">ソリューション</a></li><li><a href="{G}/company">会社概要</a></li>'
             f'<li><a href="{G}/mission">ミッション・ビジョン</a></li><li><a href="{G}/news">お知らせ</a></li><li><a href="{G}/careers">採用</a></li></ul></div>\n'
             '<div><h4>ソリューション</h4><ul><li><a href="/tsugu">tsugu（引き継ぎ書作成）</a></li><li><a href="/samecall">Samecall（判断ナレッジ管理）</a></li></ul></div>\n'
             '<div><h4>お問い合わせ</h4><ul><li><a href="/contact?type=doc">資料請求</a></li><li><a href="/contact">お問い合わせ</a></li><li><a href="/privacy">個人情報の取り扱い</a></li></ul></div>\n')


def foot(text):
    return re.sub(r'(<footer>.*?<p class="ftag">.*?</p></div>)(.*?)(\s*</div>\s*<div class="fb">)', lambda m: m.group(1) + "\n" + FOOT_COLS + m.group(3), text, count=1, flags=re.S)


def no_index(text):
    """/service（旧サービストップ）は廃止。残ったリンクは会社サイトのトップへ"""
    return re.sub(r'href="' + re.escape(P) + r'(?:#[^"]*)?"', f'href="{G}/"', text) if P else text


w = lambda name, text: open(os.path.join(D, name), "w").write(no_index(prefix(foot(brand(corp(text), name)))))
w("tsugu.html", spot)
w("samecall.html", sc)
w("poc.html", subpage("Samecall 有償PoC｜Samecall", "Samecallの有償PoC。1部署・6週間で、判断をそろえてAIに渡すところまでを実際の業務で試し、効果を前後で比べます。", "/poc", POC, script=CONTACT_JS, wide=True))
w("contact.html", subpage("お問い合わせ｜Rolebaton", "Rolebatonへのお問い合わせ・資料請求・スポットのご依頼はこちらから。", "/contact", CONTACT, script=CONTACT_JS, wide=True))
w("privacy.html", subpage("個人情報の取り扱い｜Rolebaton", "Rolebatonの個人情報の取り扱いについて。", "/privacy", PRIVACY))
w("404.html", subpage("ページが見つかりません｜Rolebaton", "", "/404", NOTFOUND, noindex=True))
if not P:
    w("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
w("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
  + "".join(f"<url><loc>{BASE}{p}</loc></url>\n" for p in ["/samecall", "/poc", "/tsugu", "/contact", "/privacy"]) + "</urlset>\n")
open(os.path.join(OUT, "_redirects"), "w").write(f"{P} {G}/#solution 301\n{P}/ {G}/#solution 301\n{P}/index.html {G}/#solution 301\n/rolebaton {G}/#solution 301\n{P}/spot {P}/tsugu 301\n{P}/scenes {G}/#solution 301\n{P}/scenes.html {G}/#solution 301\n{P}/spot.html {P}/tsugu 301\n/rolebaton/* {P}/:splat 301\n")
open(os.path.join(OUT, "_headers"), "w").write("/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: DENY\n"
  "  Strict-Transport-Security: max-age=31536000\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n/app/*\n  X-Robots-Tag: noindex\n")
for f in os.listdir(os.path.join(R, "assets")):
    shutil.copy(os.path.join(R, "assets", f), D)
# ---------- 画面モック（samecall.ai/app）：データは固定、画面遷移だけ ----------
APP_SRC, APP_OUT = os.path.join(SRC, "app"), os.path.join(OUT, "app")
os.makedirs(APP_OUT)
APP_WM = CORP_SVG.replace('class="cbl"', 'class="awm" style="height:20px;width:auto;display:block;color:#15181E"')
APP_PAL = {**PALETTE, "#F0A030": "#2D5B88", "#FFF2DC": "#E8EFF6", "#8A5300": "#1F4469", "#F3F6FA": "#F3F5F8"}


def app_page(text):
    text = re.sub(r'<svg[^>]*viewBox="0 0 64 64"[^>]*>(?:(?!<svg).)*?</svg>\s*Rolebaton</span>', APP_WM + "</span>", text, count=1, flags=re.S)
    text = text.replace("${LOGO()}Rolebaton", APP_WM.replace("`", "")).replace("https://claude.ai/artifact/WwiP3kYM6R19pGmuLN3q9H", "/app/tsugu")
    text = text.replace("mcp.rolebaton.example", "mcp.samecall.example").replace('ic:"R"', 'ic:"S"').replace("Rolebaton", "Samecall")
    for a, z in APP_PAL.items():
        text = re.sub(a, z, text, flags=re.I)
    text = text.replace("Samecall アプリ v2", "Samecall")
    text = text.replace('<script src="data.js"></script>', '<script src="/app/data.js"></script>')
    return text.replace("<head>", '<head>\n<meta name="robots" content="noindex">\n<link rel="icon" href="/app/favicon.svg">', 1)


UI_BASE = open(os.path.join(APP_SRC, "ui-base.css"), encoding="utf-8").read()
UI_APP = open(os.path.join(APP_SRC, "ui.css"), encoding="utf-8").read()
for src, dst in [("index.html", "index.html"), ("data.js", "data.js"), ("tsugu.html", "tsugu.html")]:
    text = app_page(open(os.path.join(APP_SRC, src), encoding="utf-8").read())
    if dst.endswith(".html"):  # 見た目の共通レイヤーを、元のスタイルのあとに足す
        text = text.replace("</head>", "<style>\n" + UI_BASE + (UI_APP if dst == "index.html" else open(os.path.join(APP_SRC, "ui-tsugu.css"), encoding="utf-8").read()) + "</style>\n</head>", 1)
        if dst == "index.html":
            text = text.replace("</body>", "<script>\n" + open(os.path.join(APP_SRC, "ui.js"), encoding="utf-8").read() + "</script>\n</body>", 1)
    open(os.path.join(APP_OUT, dst), "w").write(text)
for f in ["favicon.svg", "favicon-32.png", "apple-touch-icon.png"]:
    shutil.copy(os.path.join(R, "assets", f), APP_OUT)

if not cfg.get("form_endpoint"):
    print("注意: config.json の form_endpoint が未設定です（フォームは送信できません）", file=sys.stderr)
print("built:", os.path.relpath(D, R), ", ".join(sorted(os.listdir(D))), file=sys.stderr)
