/**
 * Rolebaton・SameCall 共通のお問い合わせフォームの受け口（Google Apps Script）
 * 届いた問い合わせをスプレッドシートに1行ずつ追加し、通知メールを送ります。無料・サーバー不要。
 *
 * 設定手順（約10分）
 *  1. Googleドライブで新しいスプレッドシートを作る（名前の例：Rolebaton 問い合わせ）
 *  2. メニュー「拡張機能 → Apps Script」を開き、このファイルの中身をすべて貼り付けて保存
 *  3. 下の NOTIFY_TO を、通知を受けたいメールアドレスに書き換える
 *  4. 「デプロイ → 新しいデプロイ → 種類：ウェブアプリ」
 *       次のユーザーとして実行：自分 ／ アクセスできるユーザー：全員
 *     初回は「アクセスを承認」で、スプレッドシートとメール送信の権限を許可する
 *  5. 表示された「ウェブアプリのURL」（https://script.google.com/macros/s/…/exec）を
 *     rolebaton-site と samecall-site の config.json の form_endpoint に貼り、python3 build.py を実行
 */
const NOTIFY_TO = 'you@example.com'; // ← 通知先に書き換える（カンマ区切りで複数可）
const FIELDS = [
  ['kind', 'ご用件', 40], ['company', '会社名', 100], ['name', 'お名前', 60],
  ['email', 'メール', 120], ['tel', '電話番号', 20], ['message', 'お問い合わせ内容', 2000], ['page', '流入元', 200],
];

function doPost(e) {
  const p = (e && e.parameter) || {};
  if (p.website) return ok_(); // ボット対策（人には見えない欄に入力があれば捨てる）
  const clip = (v, n) => String(v || '').slice(0, n).replace(/^[=+\-@]/, "'$&"); // 長さ制限と数式の無効化
  const vals = FIELDS.map(([k, , n]) => clip(p[k], n));
  if (!vals[1] || !vals[2] || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(vals[3])) return ok_();
  const at = Utilities.formatDate(new Date(), 'Asia/Tokyo', 'yyyy-MM-dd HH:mm');
  const lock = LockService.getScriptLock(); lock.waitLock(10000);
  try {
    const sh = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
    if (sh.getLastRow() === 0) { sh.appendRow(['受付日時', ...FIELDS.map(f => f[1])]); sh.setFrozenRows(1); }
    sh.appendRow([at, ...vals]);
  } finally { lock.releaseLock(); }
  MailApp.sendEmail({
    to: NOTIFY_TO,
    subject: `【${/samecall/.test(vals[6]) ? 'SameCall' : 'Rolebaton'}】${vals[0] || 'お問い合わせ'}：${vals[1]} ${vals[2]} 様`,
    body: `受付日時：${at}\n` + FIELDS.map(([, h], i) => `${h}：${vals[i] || '—'}`).join('\n') + '\n\n一覧：' + SpreadsheetApp.getActiveSpreadsheet().getUrl(),
    replyTo: vals[3],
    name: 'Webサイトのお問い合わせ',
  });
  return ok_();
}
function ok_() { return ContentService.createTextOutput('ok'); }
