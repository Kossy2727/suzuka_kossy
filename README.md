# suzuka_kossy

Graduation Archive 2021–2027

## 管理マニュアル

卒業文集のQRコードから開く、2021–2027年の個人制作アーカイブです。全画面の廊下から机のある年譜へ進み、制作趣旨と更新履歴で終わります。廊下と机はAIで制作したイメージ画像です。実際の校内写真への差し替え手順は「細かな設定を変更する」にあります。

### 公開版とバックアップ

2026年12月6日公開の改修版は、初版と同じURLを使用します。GitHubの `main` が本番用のソースです。文集に掲載するQRコードはこのトップページを指します。[公開サイト](https://kossy2727.github.io/suzuka_kossy/)

管理室を含む制作一式のバックアップは `suzuka_kossy-2026-12-07-management.zip`、展示デザイン公開時の版は `suzuka_kossy-2026-12-06-exhibition.zip` です。ソース、設定、管理マニュアル、公開用ファイル一式（dist/）を収録しています。静的ホスティングへ復元する場合は dist/ の中身を配置します。管理室で同期・公開する場合は正式リポジトリをcloneし、必要な設定の差分を確認して復元します。作業中の下書き・退避履歴は正式フォルダの .local-admin/ を別途コピーします。

初版は別のZIP（`suzuka_kossy.zip`）に保存しています。Gitを使う場合は `git worktree add --detach ../suzuka-first acd2f92` で初版を別フォルダに開けます。

## 日常の更新　デスクトップの「卒業記念サイト管理室」

1. Windowsのデスクトップで **卒業記念サイト管理室** をダブルクリックします。既に起動中なら同じ管理室が開きます。ブラウザのアドレスは `http://127.0.0.1:8137/` です。「保存と公開」に表示されるフルパスと main が正式なローカル制作フォルダです。編集のたびにZIPを展開する必要はありません。
2. 編集を始める前に **GitHubの最新版を取得** を押します。変更のない作業ツリーを早送りできる場合だけ更新します。プログラムも更新されたときは、一度管理室を終了し、ショートカットで開き直します。
3. 表紙の題字、企画の順番・表示、更新履歴などを編集します。**下書きをプレビュー** で見た目を確認し、**下書きを保存** を押します。保存した内容は次回の起動時にも開けます。入力中にタブを閉じると、ブラウザに未保存の警告が出ます。
4. **公開内容を確認** で、対象ファイルと行単位の変更を読みます。− が変更前、＋ が変更後です。内容が正しければ **本番サイトへ反映** を押します。管理室が公開前バックアップ、既存テスト、ビルド、コミット、通常のpushを実行し、該当コミットのActionsと公開HTMLを照合します。初回はGit Credential Managerが表示するGitHubのブラウザ認証を完了します。管理室にパスワードを入力する欄はありません。
5. **本番公開が完了しました** と表示されたら公開サイトを開きます。送信後にネットが切れたり結果の確認がタイムアウトしたりした場合は、再起動後も **配信結果を再確認** が使えます。Actionsが失敗した場合は表示された実行記録を確認します。同じコミットの失敗ジョブをGitHubで再実行した場合も「配信結果を再確認」を使います。
6. 終了は **バックアップと終了 → 管理室を終了** です。タブを閉じただけならサーバーは動作を続けます。

### 下書き・取り消し・競合

- 入力を取り消すには「読み込み時の設定に戻す」を使います。保存済みの下書きは「バックアップと終了」から退避・復元できます。復元も下書きとして扱い、本番に戻すときは差分を確認して公開します。入出力欄は予備の保管や他のPCへの移動に使えます。
- 設定は制作フォルダ内の `.local-admin/draft.json` にまとめて保存します。保存・退避・復元・公開などの前に、元の設定と下書きを `.local-admin/backups/` に記録します。日時から復元する回を選びます。必要なバックアップはこのフォルダごと別媒体にコピーしてください。これらのファイルはGitとPagesの対象外です。
- 別タブやCodexが変更を加えたときは、古い画面からの保存・公開を止めます。未保存の入力は必要に応じて「設定ファイルの入出力」で書き出します。GitHub側が先に進んだ場合は下書きを退避し、最新版を取得してから退避した状態を復元します。同じ項目が両方で変更されている場合は自動復元を止めます。バックアップJSONの draft.data を見ながら必要な値を入力してください。未追跡・ステージ済みのファイルや未公開コミットがある場合は、それらの持ち主とGitの状態を確認してから続けます。
- 公開対象は `config/site.json`、`config/modules.json`、`config/updates.json`、`config/events.json` のうち、差分画面に表示されたものです。既存ページのデザインやプログラムを変えるときは制作ブランチで作業します。管理室から初回の機能更新を公開する場合は、確認画面に設定とコードの差分が表示されます。失敗・中断した送信の候補はローカルのGit参照と `.local-admin/publication.json` で追跡します。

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

表紙の文字は縦組みです。タイトルを改行すると次の列へ移ります。紹介文は最後の「このサイトについて」に表示されます。表紙を差し替えるには site/art/ にPC用・スマートフォン用のWebPを置き、config/site.json の cover、coverSmall、coverAlt（画像の説明）、credit（素材の説明）を更新します。編集室で横位置と明るさを調整して、縦長・横長の両方で題字の読みやすさを確認してください。年譜の机を変更するときは企画の image、imageAlt と publish.json を更新します。

「動き」をオフにするか、端末の「動きを減らす」を有効にすると、表紙の固定、ズーム、文字の移動とフェードを停止します。

編集室で変更し「下書きをプレビュー」を押します。制作フォルダの設定から作った表示は「公開版プレビュー」、編集後は画面下のプレビューと「別タブで開く」で見比べられます。明るさと横位置は表紙だけ、文字サイズは表紙タイトルだけ、余白はトップの企画セクションに適用されます。年度選択の画面など、企画内部の設定は各企画で管理します。

日常の管理室では「下書きを保存」を使います。開発用プレビューで手動編集する場合は「site.json を書き出す」などで変更した種類のファイルを取得します。元の設定をバックアップしてから config/ の同名ファイルにコピーします。最初の納品版への復元には初回ZIPまたはGit履歴を使います。

企画を並べ替えるには「掲載順」を変更します。小さい順に並び、同値なら登録順です。「掲載する」を外すと次回のビルドでその企画のセクション、メニュー項目、企画フォルダが配信対象から外れます。ファイルが公開リポジトリや外部ストレージに残っていれば、そのURLからアクセスできます。

## 企画枠と年譜を更新する

管理室の「企画」で、8枠の表示名・紹介文・順番・表示を変更できます。表示名を変更しても、企画のIDとURLは引き継がれます。準備中の企画はそれぞれ modules/ 内に自分のページを持ちます。

「六年間の軌跡・行事管理」で年度を選び、新規追加または既存の行事を開きます。実施日が不明なら空欄、月だけ分かる場合は `YYYY-MM`、日まで分かる場合は `YYYY-MM-DD` を指定します。複数日にわたる行事には終了日も入れます。関連記事は「関連記事を追加」で入力し、記事掲載日はこの欄で管理します。追加した行事は初めは非表示です。掲載する行事は「公開対象に含める」を選択し、通常どおり保存、プレビュー、差分確認、公開へ進みます。

一括登録には「JSONで一括登録」のテンプレートを使います。配列の1要素が1行事です。

| 項目 | 記入方法 |
| --- | --- |
| id | 必須。半角小文字・数字・ハイフン・下線。各行事で一意にし、記入例のIDは置き換えます。 |
| year | 必須。2021〜2026を数値で記入します。年度は4月〜翌年3月です。 |
| title | 必須。行事名を記入します。 |
| start, end | 実施日・開始日と終了日。上の日付形式で記入します。空欄は `""` です。 |
| description, note | 任意。説明と、中止・延期・代替などの注記です。 |
| articles | 任意。 `[{"url":"https://…","label":"記事の題名","published":"2023-07-12"}]` のように複数登録できます。各記事の url は HTTPS、label と published は任意です。 |
| visible | 必須。`false` はこのPCのみ、`true` は公開対象です。 |

ファイルを選ぶと形式と重複を検査し、年度・日付・行事名と件数を表示します。「確認した行事を下書きに追加」を押してから「下書きを保存」します。重複はID、または年度・開始日・行事名の組み合わせで判定します。既存行事を直す場合は一覧から編集します。

非表示の行事は下書き・バックアップや `.local-admin/private-events.json` に保存されます。公開後に非表示へ変更した行事も、その行事が載っていた過去の公開Git履歴には残ります。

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

config/updates.json の配列に `{"date":"YYYY-MM-DD","text":"実際の変更内容"}` を追記します。掲載順は日付の降順です。同日の新しい履歴は、以前の項目の上に入れます。2026年12月6日にはトップのデザイン改修と初版制作の2件を記録しています。

## 制作ブランチでコードを変更した場合の検証・公開

1. テストとビルドを実行します。dist/ の中に公開対象がそろい、dev/ や原本がないことを確認します。

```powershell
python -m unittest discover -s tests -v
python tools/build.py
```

2. ローカル確認用サーバーでスマホ幅・PC幅、目次の開閉とEsc、年譜、各新規企画を確認します。Gitの変更一覧と画像を見比べます。意図しない差があれば公開前に直します。
3. GitHubで所有者と suzuka_kossy の名前を確認し、専用の公開リポジトリを使用します。無料プランの公開条件、配信サイズ等は公式資料を参照してください。[GitHub Pagesの概要](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages) ／ [利用制限](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)
4. GitHub Desktopで File → Clone repository を開き、対象リポジトリを新しいフォルダに取得します。展開した制作一式の中身をそのフォルダの直下にコピーします。.github/、.gitignore、.gitattributes を含め、dist/ や .git/ はコピー対象から外します。既存ファイルがある場合は差分を読み、変更が依頼範囲に収まっていることを確認します。Changes で対象を確認し、初回なら「卒業記念サイトの初版」を入力して Commit to main、Push origin の順に実行します。
5. GitHubの Settings → Pages → Build and deployment → Source で **GitHub Actions** を選びます。main へのpushで同梱のワークフローがテストと配信を行います。すでにソースを送った後に設定した場合は Actions → Publish graduation archive → Run workflow → main で再実行します。[公開元の公式設定手順](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
6. Actions の check と deploy がともに成功したら、Settings → Pages の **Visit site** を開きます。最終URLとトップ・詳細ページの両方を確認します。文集のQRにはこのトップURLを使用し、印刷見本を実際のスマートフォンで読み取ってから入稿します。所有者やリポジトリの改名は印刷済みURLに影響します。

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

- **保存前**は編集室の復元ボタン、**保存後で公開前**は保管しておいた設定JSONや直前のコピーから戻します。
- **公開済み**ならGitHub Desktopの History で対象コミットを確認し、Revert changes in commit で取り消しコミットを作り、テストしてpushします。後の更新が同じ箇所にある場合は差分を確認して該当箇所だけ戻します。
- 初版や節目に制作一式、公開版 dist/、外部保存素材の一覧と実ファイルを別媒体にコピーします。原本と公開許可に関する記録は非公開の場所で管理します。外部保存を使った場合、Gitのバックアップだけでは素材本体が欠けます。
- 他の静的ホスティングへ移行する場合は dist/ の中身とディレクトリ構成をそのまま移します。外部素材を移した場合は storage を更新して作り直します。印刷済みQRを生かすには元のGitHub PagesのURLを維持し、必要に応じて移転先への案内を置きます。

## AIへの依頼例

> AGENTS.mdを読んでください。modules/scenes/ に、公開許可を得たWebPを拡大閲覧できる「校内の風景」を追加してください。トップの掲載順は20です。既存企画のデザインは維持してください。共通部の変更が必要なら、理由と影響範囲を先に説明してください。公開前に差分・テスト・スマホ幅とPC幅の比較結果を見せてください。
