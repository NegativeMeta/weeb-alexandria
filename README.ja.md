# Weeb Alexandria

## プロジェクトについて

Weeb Alexandria は、アニメ、オタク、Weeb、NSFW、SFW に関する知識を、シンプルでローカルに運用できる単一のナレッジベースへ統合するプロジェクトです。

ローカル AI エージェントが質問に関連する信頼性の高い情報へアクセスできるようにし、根拠のあるデータの取得を助けることで、この知識分野におけるハルシネーションを減らすことを目的としています。

このプロジェクトには、タグの定義、エイリアス、包含関係、キャラクター、作品シリーズ、アーティスト、特徴、外見／衣装カード、情報源、そしてアニメ研究や画像生成に役立つその他の情報が統合されています。

収録範囲は段階的に拡大しています。長期的には、各ソースデータベースに存在するすべてのキャラクターと、それぞれの意味のある外見や衣装について、出典付きの構造化情報を提供することが目標です。現在はタグと wiki の広い範囲を収録していますが、レビュー済みのキャラクター／外見プロフィールは一部に限られ、まだ網羅的ではありません。

## 現在のスナップショット

現在の `tag_library.db` スナップショットには、およそ以下が含まれています。

- **142 万件のユニークタグ**
- 複数のソースにわたる **151 万件のタグレコード**
- **673,000 件の wiki エントリ**
- **592,000 件の定義付き wiki エントリ**
- **38,000 件のタグエイリアス**
- **25,000 件の有効なエイリアス**
- **24,000 件のタグ包含関係**
- **21,000 件の有効な包含関係**

データベースサイズ：約 **874 MB**。

公開済み外見プロフィール：**1098** 件（基礎 + 衣装バリエーション）。全一覧：[`docs/PUBLISHED_PROFILES.md`](docs/PUBLISHED_PROFILES.md)。

スナップショットの日付：**2026-12-13**。

これらの数値は公開済みデータベースのスナップショットに基づいており、リリースごとに変わる可能性があります。

## クイックスタート

### 1. プロジェクトを取得する

リポジトリをクローンするか、ソースファイルをローカルディレクトリにダウンロードします。

```bash
git clone https://github.com/NegativeMeta/weeb-alexandria.git "<WEEB_ALEXANDRIA_DIR>"
```

#### 代替方法：Git CLI を使わない場合

ブラウザで GitHub リポジトリを開きます。

```text
https://github.com/NegativeMeta/weeb-alexandria
```

**Code → Download ZIP** を選択してアーカイブを展開し、展開したフォルダーを `<WEEB_ALEXANDRIA_DIR>` として使用します。

### 1.1 MCP 用 Python 環境を準備する

Python 3.10 以降をインストールします。プロジェクトのフォルダーからローカル環境を作成し、`requirements.txt` に固定された MCP 依存関係をインストールします。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

`.venv` は Git の対象外です。`run.bat` や索引構築コマンドを実行する前に、各 PC で作成してください。

Parquet 形式のソースファイルを読み込むインポート／統合スクリプトを使う場合は、オプションのデータ依存関係もインストールしてください。

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-data.txt
```

### 2. データベースをダウンロードする

Hugging Face から公開されているデータベーススナップショットをダウンロードします。

```bash
hf download negativemeta/weeb-alexandria tag_library.db \
  --repo-type dataset \
  --local-dir "<WEEB_ALEXANDRIA_DIR>"
```

#### 代替方法：Hugging Face CLI を使わない場合

ブラウザでデータセットを開きます。

```text
https://huggingface.co/datasets/negativemeta/weeb-alexandria
```

**Files and versions** を開き、`tag_library.db` をダウンロードして `<WEEB_ALEXANDRIA_DIR>` に配置します。

データベースは次の場所に配置してください。

```text
<WEEB_ALEXANDRIA_DIR>\tag_library.db
```

以前の共通カテゴリマップで作成したスナップショットを使う場合は、索引を構築する前にソース別カテゴリの移行を確認してください。

```powershell
.\.venv\Scripts\python.exe scripts\normalize_combined_tag_categories.py
.\.venv\Scripts\python.exe scripts\normalize_combined_tag_categories.py --apply
```

プレビューで変更の有無を確認できます。`--apply` はデータベースを更新する前に `data/backups/` へバックアップを作成します。

### 2.1 キャラクター・コンテキスト索引を構築する（推奨）

派生索引は、キャラクター名と作品のコンテキストを分離することで、`Rika Higurashi` のようなクエリを解決しやすくします。また、次のような正規作品の関係も記録します。

```text
furude_rika → higurashi_no_naku_koro_ni
```

次のコマンドで構築または再構築します。

```bash
.venv/Scripts/python.exe scripts/build_context_index.py
```

`character_context`、`character_work_context`、`context_index_metadata` テーブルを含む `data/character_context.sqlite` が作成されます。この索引はローカルで生成されるファイルで、Git には意図的に含めていません。`tag_library.db` を置き換えた後は再構築してください。メタデータには、元データベースのサイズ、SHA-256、sidecar の状態、行数、索引スキーマのバージョンが記録されます。MCP は古い、または不完全なコンテキスト索引を無視し、通常の解決処理にフォールバックします。

### 2.2 タグ検索索引を構築する（推奨）

オプションの FTS5 索引は、タグ名とエイリアスの部分一致検索を高速化します。`tag_library.db` を置き換えた後、次のコマンドで構築または再構築します。

```bash
.venv/Scripts/python.exe scripts/build_search_index.py
```

`data/tag_search.sqlite` が作成され、元データベースの SHA-256 とインデックス行数が保存されます。このファイルは Git には意図的に含めていません。MCP はこれらの値（SQLite の sidecar ファイルを含む）を検証し、索引がない、古い、不完全、壊れている、または開けない場合はメイン SQLite クエリへ自動的にフォールバックします。

### 3. Hermes に接続する

ローカルの stdio MCP サーバーを登録します。

```bash
hermes mcp add weeb-alexandria \
  --command "C:\\Windows\\System32\\cmd.exe" \
  --args /d /c "<WEEB_ALEXANDRIA_DIR>\\run.bat"
```

### 4. LM Studio に接続する

**Program → Install → Edit mcp.json** を開き、次の設定を追加します。

```json
{
  "mcpServers": {
    "weeb-alexandria": {
      "command": "C:\\Windows\\System32\\cmd.exe",
      "args": [
        "/d",
        "/c",
        "<WEEB_ALEXANDRIA_DIR>\\run.bat"
      ]
    }
  }
}
```

新しいチャットを開始し、Weeb Alexandria の 6 つのツールが利用可能であることを確認してください。

### 5. 会話で試す

MCP ツールを手動で呼び出す必要はありません。モデルに自然な文章で質問できます。例えば：

```text
Inugami Korone がどのようなキャラクターか教えてください。Weeb Alexandria を使ってキャラクター情報と関連タグを確認しても構いません。
```

モデルは `get_character`、`search_characters`、`search_knowledge` など適切なツールを選び、結果を通常の言葉で説明できます。

### 複数タグの検索

`search_knowledge` に `blushing red face` のような複数のタグを連結したクエリを渡すと、`query_mode: "multi_tag"`、`tag_library.query_parts` の分割結果、トップレベルの `query_recommendation` が返る場合があります。エージェントは `query_recommendation.queries` を読み、それぞれのクエリについて `search_knowledge` を個別に一度ずつ呼び出し、その後で独立した検索結果をまとめてください。

書き起こしたプロンプトも同じ扱いです。クエリは句読点と短いウィンドウに分割され、品質形容詞（`finished`、`cinematic`、`controlled`、`sharp`、`focus`）は捨てられ、タグにならない組み合わせは言い換えで補正され（`adult woman` → `mature_female`）、最も具体的な 12 個までの部分が `query_parts_total` とともに返ります。単語が前方一致だけで一致した部分は、推測で答える代わりに結果なしになります（`skin` は以前 `skin_fang` を返していました）。

```json
{
  "query_recommendation": {
    "action": "search_each_tag_separately",
    "queries": ["blushing", "red face"]
  }
}
```

`red face` や `closed mouth` のように既知の複数語タグは分割せず、そのまま扱います。`Fuwawa Hololive` や `Mococo Hololive` のようなキャラクター／作品コンテキストのクエリも分割せず保持します。

## 外見・衣装カード

公開済み外見プロフィール **1098** 件（基礎 + 衣装バリエーション）の全一覧：[`docs/PUBLISHED_PROFILES.md`](docs/PUBLISHED_PROFILES.md)。

外見データは、基礎外見と衣装／バリエーションごとの独立したプロフィールに分けています。正規化されたデータは `tag_library.db` に保存されます。

- `character_appearance_profiles`：基礎外見または衣装バリエーションごとに 1 行。
- `character_appearance_features`：`hair`、`eyes`、`dress`、`footwear` など、ファセット／タグごとに 1 行。
- `character_appearance_sources`：Danbooru、Gelbooru、参照ポスト、レビュー済みシードの出典カタログ。
- `character_appearance_feature_sources`：各特徴の根拠、件数、競合情報。

任意の `data/character_appearance.sqlite` には、収集済み wiki／ポストサンプルから生成した観測値と `pending` 候補が入ります。候補は明示的にレビューして昇格するまで、MCP の正規事実として公開されません。

```bash
.venv/Scripts/python.exe scripts/build_appearance_candidates.py \\
  --character inugami_korone

.venv/Scripts/python.exe scripts/promote_appearance.py \\
  --input seeds/appearance/inugami_korone.json
```

MCP ツールは `get_character(character, variant=None, include_evidence=False, evidence_limit=100)` です。`get_character("inugami_korone")` は基礎外見とレビュー済みの `1st_costume`、`street`、`new_year` を返し、異なる衣装の特徴を混在させません。

## 構成

```text
WeebAlexandria/
├── weeb_alexandria_mcp/   アクティブな MCP サーバー
├── .venv/                  MCP 用の Python 実行環境
├── tag_library.db          統合ナレッジベース
├── raw/                    ダウンロードしたソースデータ
│   ├── animadex/           AnimaDex の元データベース
│   ├── danbooru/
│   ├── e621/               処理済みの wiki とタグデータ
│   ├── gelbooru/
│   └── danbooru_wiki_extra/
├── reports/                監査結果と手動レビューリスト
├── scripts/                データ保守・統合スクリプト
├── data/character_context.sqlite
│                           派生キャラクター・コンテキスト索引（ローカル）
├── data/tag_search.sqlite
│                           オプションの FTS5 タグ検索索引（ローカル）
├── data/backups/           データベースのバックアップ
├── CREDITS.md              クレジットと情報源
├── run.bat                 MCP 起動スクリプト
└── README.md
```

AnimaDex の元の Web アプリケーション、旧 MCP、画像アセットは現在のランタイムには含まれていません。後から復元できるよう、以下の場所に保存されています。

```text
C:\Users\johin\Code_Library\AI\WeebAlexandria_legacy_archive
```

## データベース

`tag_library.db` には以下が含まれています。

- タグとカテゴリー。
- Danbooru、e621、Gelbooru の定義。
- エイリアスと包含関係。
- `lang='llm'` としてマークされた合成定義。
- Weeb Alexandria 所有の構造化キャラクタープロファイルと特徴マッピング（`character_profiles`、`trait_definitions`、`character_traits`）。
- アーティストと作品の検索はグローバルな `tags` テーブルを使用します。

`raw/animadex/animadex.db` は初期シードの監査・復旧専用として元の名前のまま保存されています。アクティブな MCP はこのファイルを開かず、旧構造化テーブルにも依存しません。

履歴シードと移行記録は [`docs/ANIMADEX_VALUE_ANALYSIS.md`](docs/ANIMADEX_VALUE_ANALYSIS.md) に記載しています。`search_knowledge` はタグライブラリの結果を返します。構造化されたキャラクターは `search_characters` にあります。

## MCP

起動スクリプト：

```text
run.bat
```

利用可能なツール：

- `search_knowledge`
- `get_knowledge`
- `search_characters`
- `resolve_character`
- `get_character`
- `get_sources_status`

## レスポンスサイズ

すべての応答は呼び出すモデルのコンテキストに入るため、ペイロードには上限があります。

- `search_characters` は既定で `page_size=25` 件を返し、`detail: "summary"`（各特徴は `{facet, value}`）です。`evidence_tag` が必要なときだけ `detail: "full"` を指定してください。72 件のページに特徴ごとの証拠を含めると 94 KB（約 23 500 トークン）でした。
- `search_knowledge` は書き起こしたプロンプトに対して最大 12 個の `query_parts` を返し、`query_parts_total` が見つかったセグメント数を示します。
- `scripts/mcp_payload_budget.py` は 6 つのツールすべてをケースごとのバイト予算と比較し、超えた場合に失敗します。

Weeb Alexandria はローカルでクエリを実行するため、元の AnimaDex Flask サーバーを起動する必要はありません。

## 用語集

データベースの内容と MCP ツールの簡単な説明は [`GLOSSARY.ja.md`](GLOSSARY.ja.md) を参照してください。英語、スペイン語、中国語簡体字版は [`GLOSSARY.md`](GLOSSARY.md)、[`GLOSSARY.es.md`](GLOSSARY.es.md)、[`GLOSSARY.zh-CN.md`](GLOSSARY.zh-CN.md) です。

## クレジットと情報源

- [AnimaDex](https://github.com/zetaneko/AnimaDex) — 小規模な構造化シードの履歴上の情報源。帰属と移行の出所のために保持しており、アクティブなランタイム依存ではありません。
- [Danbooru](https://danbooru.donmai.us/) — wiki、タグメタデータ、エイリアス、包含関係、人気度データ。
- [e621](https://e621.net/) — wiki とタグメタデータ。
- [Gelbooru](https://gelbooru.com/) — wiki とタグメタデータ。
- [`CREDITS.md`](CREDITS.md) — 謝辞、帰属表示、情報源の詳細。
