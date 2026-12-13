# suzuka_kossy

Graduation Archive 2021–2027

## note中継ページ

卒業文集のQRコードは引き続き [サイトのルート](https://kossy2727.github.io/suzuka_kossy/) を開きます。[note中継ページ](https://kossy2727.github.io/suzuka_kossy/note/) と同じ内容を表示し、「noteを読む」を押すとnoteが開きます。

noteのリンクを変えるときは `relay/index.html` の「noteを読む」の `href` を編集します。ルートURLと `/note/` の両方に反映されます。ローカルで確認するには `python tools/build_relay.py .preview/note-relay` で新規フォルダへ出力し、`python -m http.server 8142 --bind 127.0.0.1 --directory .preview/note-relay` で開きます。繰り返し確認するときは出力フォルダ名を変えます。

本番切り替えは依頼主がプレビューを確認し、公開を明示した後に行います。GitHub Actionsは中継ページと `.nojekyll` を配信します。公開時はルートと `/note/` の表示、noteボタン、旧年譜の配信終了を確認します。旧版の復元用コードとローカルバックアップは保管します。

## 旧卒業記念サイトの管理マニュアル（保管用）

以下は卒業記念サイト制作時の記録です。

卒業文集のQRコードから開く、2021–2027年の個人制作アーカイブです。全画面の廊下から机のある年譜へ進み、制作趣旨と更新履歴で終わります。廊下と机はAIで制作したイメージ画像です。実際の校内写真への差し替え手順は「細かな設定を変更する」にあります。

### 公開版とバックアップ

2026年12月6日公開の改修版は、初版と同じURLを使用します。GitHubの `main` が本番用のソースです。文集に掲載するQRコードはこのトップページを指します。[公開サイト](https://kossy2727.github.io/suzuka_kossy/)

管理室を含む制作一式のバックアップは `suzuka_kossy-2026-12-07-management.zip`、展示デザイン公開時の版は `suzuka_kossy-2026-12-06-exhibition.zip` です。ソース、設定、管理マニュアル、公開用ファイル一式（dist/）を収録しています。静的ホスティングへ復元する場合は dist/ の中身を配置します。現在の制作版はGitHubのリポジトリから取得できます。管理室に残る下書き・退避履歴は `.local-admin/` をリポジトリとは別に保管します。

初版は別のZIP（`suzuka_kossy.zip`）に保存しています。Gitを使う場合は `git worktree add --detach ../suzuka-first acd2f92` で初版を別フォルダに開けます。

## 日常の更新と本番公開

1. 行事・企画の追加や削除、説明文・写真・デザインの変更はCodexに依頼します。CodexがGitHubの `main` と手元の変更を比較し、制作ファイルを直接編集します。
2. 差分、テスト、ローカルプレビューを確認します。依頼に「本番公開まで」と明記した場合に、CodexがGitHubの `main` へ送信し、同じコミットのGitHub Actionsと公開サイトを確認します。
3. 公開URLとQRコードは引き続き同じです。Git認証にはGit Credential Managerなど既存の認証を使います。[GitHub公式の認証方法](https://docs.github.com/en/get-started/git-basics/caching-your-github-credentials-in-git)

### 以前の管理室の下書きを参照する

- デスクトップの **卒業記念サイト管理室** は、過去の下書きの確認や書き出しに使えます。保存済みの下書きは `.local-admin/draft.json`、退避履歴は `.local-admin/backups/` にあります。どちらもGit・Pagesの対象外です。
- 古い下書きを一括復元して公開すると、現在の公開データが消えるおそれがあります。管理室からは書き出しまでにとどめ、取り込みたい項目をCodexに伝えて現在の制作ファイルと照合してください。管理室は下書きの基準コミットが現在の制作版と異なる場合、公開を停止します。
- 使い終わったら **バックアップと終了 → 管理室を終了** でサーバーを終了します。

### ショートカットを作り直す場合

Python 3.10以上とGit for Windows（Git Credential Managerを含む）を用意し、正式な制作フォルダで `python tools/install_shortcut.py` を実行します。インストールしたPythonの場所を直接指定しても構いません。Windowsが設定した実際のデスクトップに、同じPythonの pythonw.exe を使うリンクを作成します。フォルダ移転後に別の場所を指す同名リンクが残っていれば、そのリンクを確認して名前を変更してから再作成してください。

管理室はループバック接続専用です。プレビューは別ポートで開き、設定保存と公開のリクエストには起動ごとのセッション確認を使います。アカウント認証はWindowsのGit側で扱います。[GitHub公式の認証方法](https://docs.github.com/en/get-started/git-basics/caching-your-github-credentials-in-git)

## 開発用の読み取り専用プレビュー

1. ZIPを受け取った場合は、先にすべて展開します。
2. Python 3.10 以上を用意します。Windowsではエクスプローラーでこのフォルダを開き、アドレス欄に `powershell` と入力して Enter を押します。
3. 次のコマンドで確認用サーバーを起動します。PCにより `python` の代わりに `py -3` または `python3` を使います。追加パッケージは不要です。

```powershell
python tools/serve.py
```

- [公開時の表示を確認](http://127.0.0.1:8027/suzuka_kossy/)
- [自分のPCの編集室](http://127.0.0.1:8027/suzuka_kossy/dev/editor.html)
- [素材の閲覧テスト](http://127.0.0.1:8027/suzuka_kossy/dev/lab.html)

作業が終わったら PowerShell で Ctrl+C を押します。起動時に設定と素材を読み込むので、ファイルを直接直した後はサーバーを再起動します。ポートが使用中なら `python tools/serve.py --port 8030` で起動し、表示されたURLを開きます。

## 仕組みとファイルの場所

公開用ページは標準Pythonで組み立てた静的HTMLです。閲覧者にはPythonもGitHubアカウントも不要です。トップの目次・企画一覧・詳細ページの共通目次は同じ登録情報を使います。本文は静的HTMLで、目次の開閉や年度選択などの操作にJavaScriptを使用します。

| 場所 | 内容 |
| --- | --- |
| site/ | 表紙を含むトップのHTML、共通CSS、目次、素材ビューア |
| site/art/ | 表紙のWebP大小2枚とサイトのマーク |
| config/site.json | 表紙の文章・明るさ・配置・文字サイズ・余白・動き・素材の保存先 |
| config/modules.json | 企画の掲載順・公開設定・入口 |
| config/events.json | 公開する年譜の行事・日付・注記・出典 |
| config/updates.json | すべての更新履歴 |
| config/media-files.json | 共通のローカル素材の公開許可リスト |
| modules/years/ | 年譜のHTML、CSS、JavaScript、公開ファイル一覧 |
| media/ | 自分で作成する任意フォルダ。公開許可済みの共通素材を配置 |
| dev/ | ローカル編集室と、合成図形・合成音による閲覧テスト |
| tools/、tests/ | ページ作成と公開前のテスト |
| .github/workflows/pages.yml | GitHub上のテストと配信 |
| dist/ | 組み立て済みの公開版。変更は元ファイルに行う |
| AGENTS.md | AIに編集を依頼するときの引き継ぎルール |

## 細かな設定を変更する

表紙の文字は縦組みです。タイトルを改行すると次の列へ移ります。紹介文は最後の「このサイトについて」に表示されます。表紙を差し替えるには site/art/ にPC用・スマートフォン用のWebPを置き、config/site.json の cover、coverSmall、coverAlt（画像の説明）、credit（素材の説明）を更新します。横位置と明るさを調整し、縦長・横長の両方で題字の読みやすさを確認します。年譜の机を変更するときは企画の image、imageAlt と publish.json を更新します。

「動き」をオフにするか、端末の「動きを減らす」を有効にすると、表紙の固定、ズーム、文字の移動とフェードを停止します。

設定ファイルを編集したら、ローカルプレビューで変更前と見比べます。明るさと横位置は表紙だけ、文字サイズは表紙タイトルだけ、余白はトップの企画セクションに適用されます。企画内部の設定は各企画で管理します。

企画を並べ替えるには「掲載順」を変更します。小さい順に並び、同値なら登録順です。「掲載する」を外すと次回のビルドでその企画のセクション、メニュー項目、企画フォルダが配信対象から外れます。ファイルが公開リポジトリや外部ストレージに残っていれば、そのURLからアクセスできます。

## 企画枠と年譜を更新する

8枠の表示名・紹介文・順番・表示は `config/modules.json` で変更できます。表示名を変更しても、企画のIDとURLは引き継ぎます。準備中の企画はそれぞれ modules/ 内に自分のページを持ちます。

年譜の行事は `config/events.json` で更新します。依頼時に年度・行事名を伝えると対象を絞れます。実施日が不明なら空欄、月だけ分かる場合は `YYYY-MM`、日まで分かる場合は `YYYY-MM-DD` を指定します。確認できた実施期間には終了日も入れます。開催予定や参加学年が未確認の場合は注記に書き、記事掲載日は関連記事の欄に分けます。

一括データを用意する場合は `dev/timeline-template.json` を記入例に使えます。配列の1要素が1行事です。

| 項目 | 記入方法 |
| --- | --- |
| id | 必須。半角小文字・数字・ハイフン・下線。各行事で一意にし、記入例のIDは置き換えます。 |
| year | 必須。2021〜2026を数値で記入します。年度は4月〜翌年3月です。 |
| title | 必須。行事名を記入します。 |
| start, end | 実施日・開始日と終了日。上の日付形式で記入します。空欄は `""` です。 |
| description, note | 任意。説明と、中止・延期・代替などの注記です。 |
| articles | 任意。 `[{"url":"https://…","label":"記事の題名","published":"2023-07-12"}]` のように複数登録できます。各記事の url は HTTPS、label と published は任意です。 |
| visible | 必須。公開用の設定ファイルに置く行事は `true` を指定します。 |

取り込む際は既存のID、同じ年度・開始日・行事名、出典と内容を照合します。既存行事を編集するときはIDを維持します。未公開の候補は制作フォルダの外か、Git対象外の管理室の下書き・退避履歴に保存します。一度公開した行事は、設定から削除しても過去の公開Git履歴に残ります。

## 写真・動画・音声・PDFを追加する

1. 原本をリポジトリ外のバックアップに保管します。公開版を別ファイルにし、顔、氏名、背景の掲示物、位置情報、PDFのプロパティなどを確認します。公開許可を得たものだけを制作フォルダに入れます。
2. 写真は大きい辺をおおむね1600–2000pxにしたWebP/JPEGを用意します。動画はMP4（H.264/AAC、Web向けのfast start）、音声はMP3等、資料は軽量化したPDFが使えます。動画には必要に応じて日本語字幕（WebVTT）を添えます。
3. 共通のローカル写真なら `media/recess.webp` に置き、config/media-files.json に `["recess.webp"]` のように登録します。既存項目は残します。企画内に置くときは、その企画の publish.json に含めます。
4. 企画ページに下のようなコードを置きます。素材はボタンを押した時点で取得します。PDFの埋め込みを利用できない機種では「元のファイルを別のタブで開く」を使用できます。写真には内容が伝わる代替テキストを入れます。

```html
<div id="collection"></div>
<script type="module">
  import { mediaButton } from '../../media.js';
  document.querySelector('#collection').append(mediaButton({
    kind: 'photo', store: 'media', path: 'recess.webp',
    title: '休み時間の窓辺', alt: '窓辺の机に午後の光が差している'
  }));
</script>
```

この例の写真は同梱していません。kind は photo、video、audio、pdf から選びます。字幕は動画に `captions: {store: 'media', path: 'speech.vtt'}` を追加します。企画内素材なら `store: 'local', path: 'modules/企画ID/ファイル名'` を指定します。ファイル名には / で区切った普通の相対パスを使います。動作する4形式の例は dev/lab.html にあります。

## 新しい企画を追加する

例として「校内の風景」を新設する場合の手順です。公開できる内容ができるまでは制作フォルダと素材を手元で保管してください。

1. `modules/scenes/` を作り、独自の index.html、scenes.css、scenes.js を配置します。フォルダ内の独自設定を scenes.json に分けることもできます。
2. 各HTMLの head に `<meta name="robots" content="noindex,nofollow">`、`<meta charset="utf-8">`、モバイル用 viewport、ページタイトルを入れます。文書には `lang="ja"` を指定します。独立したページからトップへ戻るリンクを用意します。
3. 企画の publish.json に、配信してよい相対パスだけを列挙します。例は `["index.html","scenes.css","scenes.js","cover.webp"]` です。
4. config/modules.json の配列に次の1件を追加します。image は同じ企画フォルダを基準にした紹介画像です。不要なら空文字にします。

```json
{
  "id": "scenes", "title": "校内の風景", "subtitle": "校内で見つけた光景",
  "label": "Photographs", "order": 20, "visible": true,
  "inline": "", "page": "index.html", "image": "cover.webp"
}
```

トップ内で体験させるなら inline に `inline.html` を指定して公開一覧に加えます。frame内に独立文書として読み込むため、企画専用CSSがトップや別企画に適用されません。埋め込みHTMLに `<script src="../../embed.js" defer></script>` を追加すると、本文高の変化がトップへ伝わります。どちらかの入口があれば inline と page は片方を空欄にできます。ファイルは企画フォルダの階層に合わせて相対参照します。

共通の目次を使う詳細ページは modules/years/index.html を参照してください。body の先頭に `{{COMMON_HEADER}}` を置くと、ビルド時に目次が入ります。共通CSSと shell.js、本文の `id="content"` も年譜と同じように指定します。独自デザインの企画は自分のヘッダーを作れます。IDは公開リンクになるので、掲載後も維持します。

### 企画に合わせて場面を作る

scene を省略すると、image がある章では画像と本文が見開きになります。スマートフォンでは写真、見出し、操作部の順に読めます。画像のない章は一段組みです。imageAlt に写真の内容を記述します。

全面を独自に構成する場合は登録情報に `"scene": "canvas"` と `"inline": "inline.html"` を指定します。企画のHTMLが画面幅いっぱいの独立枠を使います。page があれば詳細への入口も残ります。企画のJavaScriptでスクロールに反応させる場合は、下記の通知を任意で受け取れます。CSSやJSは企画の中に置き、スクロール操作は親ページに任せます。

```javascript
window.addEventListener('message', event => {
  if (event.origin !== location.origin || event.source !== parent) return;
  if (event.data?.type !== 'archive:scene') return;
  // progress は場面が画面下端に入ってから上端に消えるまでの 0〜1。
  // motion が false のときは静止状態を使う。
  const value = event.data.motion ? event.data.progress : 0;
  document.body.style.setProperty('--progress', value);
});
```

## 更新履歴

config/updates.json の配列に `{"date":"YYYY-MM-DD","text":"実際の変更内容"}` を追記します。掲載順は日付の降順です。同日の新しい履歴は、以前の項目の上に入れます。

## 制作ブランチでコードを変更した場合の検証・公開

1. テストとビルドを実行します。dist/ の中に公開対象がそろい、dev/ や原本がないことを確認します。

```powershell
python -m unittest discover -s tests -v
python tools/build.py
```

2. ローカル確認用サーバーでスマホ幅・PC幅、目次の開閉とEsc、年譜、各新規企画を確認します。Gitの変更一覧と画像を見比べます。意図しない差があれば公開前に直します。
3. GitHubで所有者と suzuka_kossy の名前を確認し、専用の公開リポジトリを使用します。無料プランの公開条件、配信サイズ等は公式資料を参照してください。[GitHub Pagesの概要](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages) ／ [利用制限](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)
4. 本番公開の指示がある場合、GitHubの最新 `main` と公開するコミットの差分を確認します。下書き・原本・認証情報が含まれていないことを確かめ、通常のpushでGitHubの `main` に反映します。公開前のソースと、置き換える設定は手元にバックアップします。
5. Pagesの公開元は **GitHub Actions** です。`main` へのpushで同梱のワークフローがテスト、ビルド、配信を行います。[公開元の公式設定手順](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
6. 送信したコミットの `check` と `deploy` が成功したら、公開URLでトップ・詳細ページと変更箇所を確認します。文集のQRにはこのトップURLを使用し、印刷見本を実際のスマートフォンで読み取ってから入稿します。所有者やリポジトリの改名は印刷済みURLに影響します。

公開HTMLに noindex を付けています。サイトはURLを知っている人が閲覧でき、公開リポジトリの履歴も読めます。限定共有が必要な資料は別途アクセス制御のある場所で扱います。配信先や外部ストレージを変更しても、サイト本体へ向いたQRは同じURLで使用できます。

## 表示の回帰テスト

標準テストはプロジェクト配下のリンク、noindex、履歴、企画追加時の他企画ファイル、非表示企画・未登録素材の除外を検証します。表示テストは任意の開発用 Node.js、Playwright と Edge を使います。初回制作では4幅で実行しています。

繰り返す場合はこのフォルダで `npm install --no-save --package-lock=false playwright` を実行します。確認用サーバーのほかに、別のターミナルで `python tests/serve_comparison.py` を起動します。これは一時コピーに比較用の企画を1件追加し、127.0.0.1:8028 に配信します。次のコマンドは3つ目のPowerShellで実行します。

```powershell
$env:ARCHIVE_ADDITION_URL = 'http://127.0.0.1:8028/suzuka_kossy/'
node tests/browser.cjs .verification/review-01
```

画像の保存先には毎回新しい名前を使います。比較用企画の追加前後で既存年譜の画像が一致しない場合や操作に失敗した場合はエラーで終了します。過去版からの見た目の変更は同一環境で撮影した画像どうしを比較します。初回の納品にはスマホとPCの確認画像もあります。CIで自動実行される範囲はPythonの検査とビルドです。

## 素材が大きくなったら

初期版はGitHub Pagesだけで配信できます。写真・映像を移すときは共通素材のキーを保ったままアップロードし、config/site.json の storage.media を配信URLに変更します。例は `https://media-worker.example-account.workers.dev/` です。変更後は config/media-files.json から移設済みのパスを外し、不要になった公開コピーを整理します。

独自ドメインを取得しない個人制作なら、**非公開のR2バケットを、読み取り専用のWorkerから workers.dev で配信する方法**が候補です。r2.dev は開発用です。公開用のオブジェクトだけを専用バケットに置き、WorkerにはGETとHEAD、正しいContent-Type、Content-Length、動画のRangeと206・416応答を実装します。外部字幕などを読み込む場合はPagesのオリジンに合わせてCORSも設定します。導入時はスマホで途中からの再生、PDF、キャッシュ、字幕を実際に確認します。[R2公開方式](https://developers.cloudflare.com/r2/buckets/public-buckets/) ／ [workers.dev](https://developers.cloudflare.com/workers/configuration/routing/workers-dev/) ／ [R2バインディング](https://developers.cloudflare.com/workers/runtime-apis/bindings/r2/)

2026年12月の確認時点で、R2 Standardの無料枠は月10 GB-month、Class A 100万回、Class B 1,000万回です。保存量・操作回数の超過で料金が発生し得ます。Workers Free の上限は別枠です。導入を決めた時点で料金、見積もり、通知方法を再確認し、契約・支払い設定は所有者が判断します。[R2料金](https://developers.cloudflare.com/r2/pricing/) ／ [Workers料金](https://developers.cloudflare.com/workers/platform/pricing/)

## 変更を戻す・バックアップする

- **公開前**はGitの差分とバックアップを比較し、対象の設定やファイルだけを戻します。
- **公開済み**なら対象の変更を特定し、取り消しコミットを作ってテストします。改めて本番公開の指示があればpushします。後の更新が同じ箇所にある場合は差分を確認して該当箇所だけ戻します。
- 初版や節目に制作一式、公開版 dist/、外部保存素材の一覧と実ファイルを別媒体にコピーします。原本と公開許可に関する記録は非公開の場所で管理します。外部保存を使った場合、Gitのバックアップだけでは素材本体が欠けます。
- 他の静的ホスティングへ移行する場合は dist/ の中身とディレクトリ構成をそのまま移します。外部素材を移した場合は storage を更新して作り直します。印刷済みQRを生かすには元のGitHub PagesのURLを維持し、必要に応じて移転先への案内を置きます。

## AIへの依頼例

> 2025年度の「5年生 沖縄研修旅行」の説明文を、次の文章に変更してください。実施日・注記・記事リンクはそのままにし、プレビューを確認できる状態にしてください。

> AGENTS.mdを読んでください。modules/scenes/ に、公開許可を得たWebPを拡大閲覧できる「校内の風景」を追加してください。トップの掲載順は20です。既存企画のデザインは維持してください。共通部の変更が必要なら、理由と影響範囲を先に説明してください。公開前に差分・テスト・スマホ幅とPC幅の比較結果を見せてください。

> 確認した変更を本番公開してください。GitHub Actionsの実行結果と公開URLでの動作を確認してください。
