Anima 2.9Bのデータセットを基準にしたタグ補完辞書です。使いたい方を1つ選んでください。

Full（全部入り・418,412タグ）— 2026年7月31日版に、2025年9月19日版にのみ残っていた100,116個のタグを追加。低頻度タグや旧表記も探したい方向けです。共通タグには7月版のデータを使用しています。
Lite（軽量・318,296タグ）— 投稿数10件以上を収録した7月版とAnima補助タグに絞り、読み込み・検索の対象を減らしました。絵師タグも収録しています。

両版ともWebUI Tag Autocomplete用（タグ・日本語翻訳の分割CSV）とComfyUI Autocomplete Plus用（統合CSV＋Anima補助辞書）を同梱しています。件数は補助タグを含む重複なしのタグ名数です。

Choose one edition of this Anima 2.9B dataset-based dictionary. Full (418,412 unique tags) combines the July 31, 2026 dictionary with 100,116 additional tag names from the September 19, 2025 release. Shared entries use the July data. Lite (318,296 unique tags) uses the July dictionary’s 10-post cutoff plus the Anima prompt terms, giving autocomplete fewer entries to load and search. Both editions include artist tags, Japanese search terms, and files for both WebUI and ComfyUI.

### 導入 / Installation

ZIPを展開し、まず `Full/` または `Lite/` を1つ選んでから、お使いのUIのフォルダを開いてください。

- **WebUI** — `WebUI/` の2つのCSVをTag Autocomplete拡張の `tags/` に置きます。Tag filenameにタグ辞書、Translation filenameに名前が `danbooru_translations_` で始まるファイルを指定します。日本語検索には Search by translation を有効にし、旧3列翻訳形式はオフにします。
- **ComfyUI** — `ComfyUI-Autocomplete-Plus/` の2つのCSVを `custom_nodes/comfyui-autocomplete-plus/data/` に置きます。使用する辞書は選んだ版の統合CSVと共通のAnima補助CSVです。日本語検索語は統合CSVに含まれます。旧辞書やもう一方の版も読み込んでいる場合は、辞書選択から外してください。

Extract the ZIP, then choose either Full or Lite. For WebUI, copy both CSVs from its WebUI folder into the extension’s tags folder and select the matching tag and translation files. For ComfyUI, copy the two CSVs from its ComfyUI-Autocomplete-Plus folder into the extension’s data folder and use the combined dictionary and Anima supplement from that edition. Load only one edition at a time.