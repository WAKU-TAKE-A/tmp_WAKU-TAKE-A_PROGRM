# AGENT_MANUAL.md — WAKU-TAKE-A PROGRAM サイト運用手順書

このリポジトリ（tmp_WAKU-TAKE-A_PROGRM）は、サイト https://waku-take-a.github.io/ の
作業リポジトリである。本書は Windows 上で作業するエージェント向けの手順書。
公開先リポジトリは WAKU-TAKE-A/WAKU-TAKE-A.github.io（別クローン）。

## 全体像

```
index_base.html (本体: TiddlyWiki 5.4.1 単一ファイル / 2026/12/5時点)
  -> etc/build_site.ps1 (一発ビルド)
  -> hp_out/ (完成サイト: 本体 235 ページ + リダイレクト 96 ページ = 計 331 ページ)
  -> etc/publish_site.ps1 (Pages リポジトリへコピー + 旧ページ削除)
  -> 人間が git status を確認して commit / push (エージェントは push しない)
```

旧来の手順（Node版TWサーバー + ブラウザ import + FastCopy + Convert_C_hp.py）は廃止。
サーバー起動もブラウザ import も不要。

## 環境

- Windows, PowerShell
- Node.js (LTS), Python 3
- TiddlyWiki 5.4.1 は初回ビルド時に etc/ へ npm install される (etc/package.json)
- 長いパス対策（必須）: 公開先リポジトリには最長234文字のファイル名があり、Windowsの260文字制限に当たる。クローン前に `git config --global core.longpaths true` を実行し、あわせて短いフォルダ名でクローンする（例: C:\GIT\pages）。既定名のままでは C:\GIT\WAKU-TAKE-A.github.io でも最長263文字になり不足する。
- ビルド出力も同じ長さのファイル名を含む。作業リポジトリが深い場所にある場合は `build_site.ps1 -Out C:\GIT\out` のように短い出力先を指定し、`publish_site.ps1 -BuildOut` も同じ場所に合わせる。

## ビルド

```powershell
cd etc
powershell -ExecutionPolicy Bypass -File .\build_site.ps1
# 現行公開サイトと比べる場合:
powershell -ExecutionPolicy Bypass -File .\build_site.ps1 -Reference <公開サイトのクローン>
```

build_site.py の処理: 本体読込 → 公開フィルタで静的ビルド → 整形
(サブタイトル除去 / convert_title.csv のタイトル変換 / GA4+AdSense を全ページへ /
index.html 専用処理) → img・ロゴ・AsciiDocサンプルの引き継ぎ →
redirects.csv からリダイレクト HTML 生成 (GA4/AdSense なし) → 差分サマリ出力。

公開フィルタの要点: フッター等の部品 tiddler は wiki から取り除いてはいけない
(記事が参照する)。描画対象だけをフィルタで選ぶ。除外条件は build_site.py の
PUBLISH_FILTER と EXCLUDE_* を参照。

## ビルド後の検証 (必須)

次をすべて確認し、結果をレポートに書くこと（`python tools/verify_build.py` で 1〜7 の自動検証と品質チェックを一括実行できる）。

1. ページ数が本体 235 (TW 230 + AsciiDocサンプル 5) + リダイレクト 96 (計 331)。増減したら理由を特定する
2. 本体 235 ページに GA4 (G-RB0F8HLXSX) が 1 回だけ入り、UA (UA-80755908-2) が無い（リダイレクト 96 ページには GA4 / AdSense を入れない）
3. 作業用ページ (★★★*, *のフッター, TopThumbnail_*, GettingStarted, IconGallery)
   が出力に含まれていない
4. AsciiDoc_Sample_003〜007.html が出力にある
5. index.html のタイトルが「Home: WAKU-TAKE-A PROGRAM -- ...」になっている
6. -Reference を付けた場合、新規ページが 0 件であること
7. 本文の想定外差分が無いこと (既知の想定内差分は次節)

## 既知の想定内差分 (2026-12-05 ベースライン)

- 日付: 新方式では本体の作成/更新日がそのまま出る (旧方式は import 日時に化けていた)
- Markdown 記事 10 件 (OCV_*.md / WK_*.md): 旧公開版は [[タイトル|URL]] が
  生テキストで表示されていたが、新方式では正しくリンクになる (改善)
- 3 件 (Blur_GaussianBlur_MedianBlur / EdgeExtraction / SelectROI): 旧公開版にだけ
  残っていたタグ行が消える (本体が正)

## 修正の分担 (どこを直すか)

| 対象 | 直す場所 |
|---|---|
| 記事の本文 | 本体 index_base.html (TiddlyWiki で編集。単一ファイルのまま。エージェントは `tools/tw_tool.py` 経由で編集) |
| GA / AdSense / 全ページ共通の整形 | etc/build_site.py |
| スラッグ名ページのタイトル | etc/convert_title.csv |
| 旧 URL からのリダイレクト | etc/redirects.csv |
| 削除する旧ページ | etc/legacy_delete.txt に追記 |

公開済み HTML を直接編集してはいけない。再生成で消える。

## エージェント用ツール（tools/）

エージェントが `index_base.html` の読み取り・編集やビルド後検証を行うときは、毎回ワンオフのスクリプトを書かず `tools/` の標準ツールを使うこと（Python 3 標準ライブラリのみ、UTF-8 / LF / `\u003C` エスケープ / `modified` 更新を自動保証する）。

- **`tools/tw_tool.py`**: `index_base.html` 内の `tiddlywiki-tiddler-store` を操作する CLI
  - 一覧・検索・取得: `list --tag <TAG>` / `search "<pat>" --tag <TAG>` / `get <title> --lines`（`--out <file>` で書き出し可）
  - 編集・作成・削除: `replace <title> --old-file a.txt --new-file b.txt`（既定で 1 件一致のみ許可、全置換は `--all`）、`set <title> --file body.txt`（新規は `--create`、変更確認は `--dry-run`）、`delete <title>`
  - 差分・静的監査: `diff --stat`（`HEAD` との tiddler 単位の差分）、`audit --tag <TAG> --urls`（内部 wikilink 切れ・ローカル画像欠損・外部 URL 抽出）
- **`tools/verify_build.py`**: `hp_out/` のビルド後検証を自動実行する CLI
  - 全般検査: `python tools/verify_build.py`（ページ数、GA4/UA、リダイレクト HTML、除外ページ漏洩、AsciiDoc サンプル、`index.html` タイトル、`sitemap.xml`、リンク切れ/画像欠損）
  - カテゴリ厳格検査: `python tools/verify_build.py --tag <TAG> --strict`（対象カテゴリの `tc-tiddlylink-missing` や画像欠損を 1 件でも検出したら終了コード 1）

## 公開

```powershell
cd etc
powershell -ExecutionPolicy Bypass -File .\publish_site.ps1 -PagesRepo <Pagesクローンのパス>
```

- hp_out の中身を Pages リポジトリへコピーし、legacy_delete.txt の 38 件を削除する
- スクリプトは commit / push しない。git status を人間が確認してから公開する
- home_v2/ と test-site/ はビルド対象外。触らない

## レポート形式 (実行ごとに)

次を短く報告する: ビルド成否 / ページ数 / 検証 1〜7 の結果 /
想定外差分があればページ名と内容 / 公開した場合は削除件数と git status の要約。

## トラブル時

- tiddlywiki.js が無い: etc/ で `npm install` を実行する
- ページ数が合わない: 本体に tiddler が増減していないか、除外条件に
  新しい部品 (フッター等) が漏れていないかを確認する
- 特定ページだけ崩れる: そのページを -Reference の現行版と比べ、
  原因が本体・スクリプト・CSV のどれかを切り分けてから直す

## 記事手順の実機検証（エージェント向け）

- `RunMultipleBatFiles.exe` を使う記事（`asciidoc_pdf_simple_install` 等）は、GUI ランチャーである `RunMultipleBatFiles.exe` を実行する必要はない。同フォルダ内の `List_Bat.txt` に書かれたバッチ・コマンドを CLI から順に実行すればよい
- PowerShell の `>` リダイレクトは UTF-16LE（BOM 付き）になるため、`gem environment gemdir > gemdir.txt` のようなファイル出力は `cmd /c` 経由で実行する
- 外部 URL からのダウンロードを含む手順（フォント取得など）を検証するときは、コマンドの終了コード 0 だけでなく、保存されたファイルのサイズや先頭バイト（HTML エラーページや GitHub `/blob/` ページが保存されていないか）も確認する

### ImageJ 関連

- **JDK バージョン**: ImageJ / プラグイン開発・実機検証には **JDK 17 LTS（Chocolatey の `zulu17`）** を使用すること。Java 25 では ImageJ プラグインに不具合が出るため使用しない。なお `zulu17` は `PATH` のみ追加され `JAVA_HOME` は自動設定されない点に注意する
- **CLI からのマクロ実行・検証**: `ImageJ.exe -batch` は `javaw.exe` 起動のため標準出力（`print()`）が出ず終了しない場合がある。CLI 検証は `java -cp <ij.jar> ij.ImageJ -ijpath <ImageJフォルダ> -batch <macro.ijm> [引数]` を使うこと
- **ハング対策**: `-eval` や `-help` は GUI が開いたまま終了しないため自動検証に使わない。`-batch` でもエラーやダイアログ発生時に JVM が残留することがあるため呼び出し側でタイムアウトを設定する。また複数ウィンドウを切り替えるマクロは `setBatchMode(true);` を入れないとハングすることがある
- **OpenCV 連携（`IJToolsUsingOpenCV`）**: `OCV_*` プラグインを実行する前に必ず `OCV__LoadLibrary`（`run("Load Library (OpenCV)");`）でネイティブライブラリをロードすること。OpenCV 4.7.0 以降の手順は `use_opencv470_or_later_from_ImageJ` を正とし、旧記事 `imagej_use_opencv` と混同しないこと
- **記事一覧とスラッグ表示**: 英語スラッグ化した記事に対して `<<list-links filter:"...">>` を使うと英語スラッグ名がそのまま表示される。日本語タイトルで一覧表示したい場合（`imagej_macro_tips` 等）は `[[日本語タイトル|英語スラッグ]]` の明示リンクで記述すること

### IronPython 関連

- **ランタイム2系統の使い分け（`net8.0` / `net462`）**: `IronPython.*.*.*.zip`（ドット区切り）の `Install-IronPython.ps1` で `net8.0` 版（`ipy.bat`）と `net462` 版（`ipy.exe` / `ipyc.exe`）の両方を構築できる。`net8.0` 版は `ipy.runtimeconfig.json` が `Microsoft.NETCore.App` のみを読み込むため、既定では `System.Windows.Forms` や `wpf` が動かない。WPF / WinForms / `ipyc.exe` / `R.NET` 記事は `net462` 版の `ipy.exe` で検証すること
- **`.NET 8.0` の `System.Drawing` 参照**: `net8.0-windows`（`UseWindowsForms=true`）を `dotnet build` しても `System.Drawing.Common.dll` は出力フォルダにコピーされない。IronPython `.NET 8.0` から使う場合は `C:\Program Files\dotnet\shared\Microsoft.WindowsDesktop.App\8.0.*` をパスに追加し、`System.Drawing.Common.dll` と `Microsoft.Win32.SystemEvents.dll` を `clr.AddReferenceToFileAndPath` で明示参照すること
- **C# ライブラリのビルド（Visual Studio なし）**: `.NET 8.0` プロジェクトは `dotnet build -c Release` で直接ビルドできる。旧 `.NET Framework 4.8` ライブラリ（`BindableBase` / `LivetCask` / `R.NET` 等）も、`TargetFramework=net48` と `Microsoft.NETFramework.ReferenceAssemblies` を指定した一時 SDK-style `.csproj` を使えば `dotnet build` でビルド・NuGet 復元できる（標準の `csc.exe` は C# 5 までのため `?.` 等で失敗する点に注意）
- **CLI 実行とハング・ゴミファイル対策**: `ipy.bat -c` に改行を含む複数行コードを PowerShell から渡すと 1 行目しか実行されないため、検証コードは `.py` ファイルに保存して実行する。WPF 検証は `ContentRendered` 内で確認後に `win.Close()` して自動終了させ、`Cv2.ImShow` / `MessageBox` / `input` 等はヘッドレス検証またはモックでハングを防ぐ。`ExampleOfNLog` 等でデスクトップに出力されたテストログは検証後に削除する
- **環境変数と R 連携**: `IRONPYTHON_HOME` や `R_HOME`（Chocolatey `r.project` 導入先など）はシステム環境変数を汚さず、検証セッション内（`$env:IRONPYTHON_HOME` / `$env:R_HOME`）で設定すること
