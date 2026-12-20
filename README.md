# Samecall サービスページ（samecall.ai/service）

- `dist/` … 公開用一式（index / spot / contact / privacy / 404 / OGP画像 / favicon / robots.txt / sitemap.xml / _headers）
- 元原稿は `src/`。直したら `python3 build.py` で `dist/` を作り直す
- 設定は `config.json`（ドメイン・フォーム送信先・会社情報・SNSのURL）
- 公開は Cloudflare Workers（設定は `wrangler.jsonc`。main に push すると自動で公開）
- フォームの受け口は `form/apps-script.gs`（Googleスプレッドシート＋通知メール、無料）

## 公開までの手順

| # | 作業 | 担当 | 時間 |
|---|---|---|---|
| 1 | ドメインを決めて取得（Cloudflare Registrar） | あなた | 15分 |
| 2 | フォームの受け口を作り、URLを `config.json` の `form_endpoint` に入れる | あなた → 私がビルド | 10分 |
| 3 | GitHubリポジトリ作成 → push | 済 | — |
| 4 | Cloudflare Workers でリポジトリを接続、カスタムドメインを設定 | あなた | 15分＋反映待ち |
| 5 | Web Analytics を有効化、Search Console に登録して sitemap.xml を送信 | あなた | 15分 |
| 6 | 本番でフォームのテスト送信・スマホ表示・OGP表示を確認 | 一緒に | 15分 |

### 1. ドメイン
1. https://dash.cloudflare.com でアカウントを作る
2. 「Domain Registration → Register Domains」で候補を検索し、購入（.com は年 約$10）
3. 決めたドメインを `config.json` の `domain` に入れる

### 2. フォーム
`form/apps-script.gs` 冒頭の手順どおり。通知先 `NOTIFY_TO` は取得済みのメールアドレスにする。

### 4. Cloudflare Pages
1. 「Workers & Pages → Create → Pages → Connect to Git」で 3 のリポジトリを選ぶ
2. Build command：なし／Build output directory：`dist`
3. デプロイ後「Custom domains」で取得したドメインを追加（Cloudflareで取得したドメインなら自動設定）

## 費用
| 項目 | 初期 | 月額 |
|---|---|---|
| ドメイン（.com） | 約1,600円 | 約130円（年額を月割り） |
| Cloudflare Pages / Analytics | 0円 | 0円 |
| フォーム（Google Apps Script） | 0円 | 0円 |

- 一番上の会社メニュー（メガメニュー）は `src/corp-nav.html` / `corp-nav.css` / `corp-nav.js.html`。samecall-site の `src/nav.*` と同じ内容なので、直すときは両方そろえる

## 未提供の機能（サイトには表示しない・社内メモ）
2026/12/20 にサイト上の「提供予定」表示をすべて外した。以下はまだ提供していないので、商談では「提供予定」と伝えること。

- 判断の候補（発言から判断を自動で抽出）
- 食い違いの検出／論点（割れている判断と、基準がない場面）
- 送信前チェック（基準と違うAIの回答を、顧客に出る前に止める）
- AIスキル（基準・理由・例外をAIが参照できる形に）／人もAIも同じ判断台帳を参照して答える
- 見直し期限（オーナーへの通知、期限切れの基準をAIに渡さない）
- 属人化リスク（1人に依存する判断と代替者）
- ガードレール／AIに任せる・人に回すの条件設定、判断台帳を根拠にAIが答える
- AI連携（Claude・ChatGPT・Microsoft Copilot）
- AIの判断の統制（セキュリティの項目）
- 部署・役割ごとの閲覧権限
- 継続プラン（月額）そのもの
