[English](README.md)

## 日本語

**Anima Lite は、Windowsで Anima Turbo を使うための非公式UIです。** NVIDIAのGPUでもCPUでも、このPCでイラストを生成できます。作例を選び、日本語でタグを探してプロンプトを書き換え、結果を見比べられます。

**[Windows x64 版 ZIP をダウンロード](https://github.com/ukr8b3g-cmyk/Anima-Lite/releases/latest/download/Anima-Lite-Windows-x64.zip)** ・ [リリースとSHA-256](https://github.com/ukr8b3g-cmyk/Anima-Lite/releases/latest) ・ [利用条件とクレジット](THIRD_PARTY_NOTICES.md)

![日本語のメイン画面。魔法の図書館で本を読む魔法使いと青い蝶](readme/anima-lite.png)

**v0.1.1の修正**　「変更」「参照先を追加」のフォルダー選択画面がアプリの裏に隠れる問題を修正しました。パスを直接入力することもできます。Pythonは同梱済みです。オフラインで使う場合は [USBで持ち運ぶ手順](#usbメモリで別のpcへ持ち運ぶ) を先に確認してください。

### 最初の1枚を作る

1. リリースの **Anima-Lite-Windows-x64.zip** をダウンロードし、書き込み可能な場所にすべて展開します。中の **Anima Lite** フォルダーで **Anima Lite.exe** をダブルクリックすると、Microsoft Edgeで操作画面が開きます。PythonとPillowは同梱済みです。ComfyUIやStrata Chatのインストールも不要です。
2. 画面上部で使用するデバイスを確認します。GPUとCPUを切り替える場合は、いったん「あとで」を押してデバイスを変更し、準備画面を開き直します。モデルやエンジンが手元にある場合は、**「参照先を追加」** でフォルダーを指定します。内容が一致したファイルはそのまま使えます。
3. ファイルの一覧と取得容量を確認します。モデルとLuc LoRAの利用条件に同意する場合はチェックを入れ、**「準備を開始」** を押します。不足分だけを自動でダウンロードし、SHA-256で照合します。「あとで」を選んだ場合は「利用条件を確認」から戻れます。
4. 最初はプロンプトを変えずに **「画像を生成」** を押してみてください。生成画像をクリックすると拡大し、画像の外側をクリックするかEscキーを押すと閉じます。「保存先を開く」で画像ファイルを確認できます。

初回はブラウザーの言語に合わせて表示します。初回の準備画面またはメイン画面上部の「English」「日本語」で切り替えられます。選んだ言語は次回も引き継ぎます。

<details>
<summary>初回の準備画面と既存ファイルの使い方</summary>

![モデルとエンジンをすべて検出したときの準備画面](readme/setup.png)

歯車の「設定」→「モデルとエンジン」から参照先の追加、再確認、登録解除ができます。参照先を外しても元ファイルは残ります。ダウンロードが中断したら「再開」を押してください。準備したデバイスではオフラインでも生成できます。

</details>

### ダウンロードと展開後の容量

| Windows x64版 | CPU | NVIDIA GPU |
| --- | ---: | ---: |
| リリースのZIP | 65.3 MB | 65.3 MB |
| 展開後のアプリ本体 | 95.0 MB | 95.0 MB |
| 新規PCでの追加ダウンロード | 1.96 GB | 2.95 GB |
| 本体＋モデル＋展開済みエンジン | **2.09 GB** | **3.43 GB** |

ファイルサイズは十進表記の概算です。最下段には元のZIP、一時ファイル、ブラウザーのデータ、辞書の索引、キャッシュ、生成画像を含みません。初回はPC側に **6 GB以上の空き** を見込んでください。CPUとGPUの両方を準備しても、モデル3点は共用するため合計は約 **3.49 GB** です。

### USBメモリで別のPCへ持ち運ぶ

**対応するWindows PCなら、USBから起動できます。** 移動先でネットが使えるかどうかで準備が変わります。

- **移動先でネットが使える場合**　展開した **Anima Lite** フォルダーを丸ごとUSBへコピーします。移動先で起動し、利用条件に同意すると、不足分だけを取得します。通常の取得先は移動先PCの `%LOCALAPPDATA%\AnimaLiteStandalone` です。
- **移動先がオフラインの場合**　先にネットが使えるPCで、移動先で使うデバイスの準備を済ませ、アプリを閉じます。エクスプローラーのアドレス欄に上記のパスを貼り付け、**models** と **engines** をUSBの **Anima Lite.exe** と同じ階層にコピーします。既存ファイルを再利用した場合は「設定」→「モデルとエンジン」で実際の場所を確認し、該当するモデルと、ライセンス文書を含むエンジンフォルダーを下図のように配置してください。元のPCのファイルはそのまま残します。

```text
Anima Lite/
  Anima Lite.exe
  app/   runtime/   loras/   licenses/   readme/   …
  models/
    q4.gguf
    te.gguf
    taew2_1.safetensors
  engines/
    f5917dd/
      cpu/       （CPU用）
      gpu/       （NVIDIA CUDA用）
```

エンジンは使う方だけで構いません。移動先のGPUが分からなければ **CPU用** を準備するのがおすすめです。移動先でも同じデバイスを選び、初回画面で必要なファイルがすべて見つかり、**「追加ダウンロードなし」** と表示されることを確認してから、利用条件を確認してください。不足があれば「参照先を追加」で場所を指定するか、オンラインで準備を済ませます。これは自分のPC間で持ち運ぶ手順です。第三者にモデルなどを渡す場合は、各配布条件を確認してください。

**移動先PCに残るもの**　設定、履歴、Edgeのプロファイル、辞書の索引はWindowsのユーザー領域に作られます。画像の初期保存先は `%USERPROFILE%\Pictures\Anima Lite` です。画像も持ち運ぶ場合は **「設定」→「画像の保存」→「変更」** から書き込み可能なUSBのフォルダーを選び、「設定を保存」を押します。移動先でドライブ文字が変わった場合は保存先を確認し直してください。USBを取り外す前にアプリを閉じます。

**動作条件**　Windows 11 x64、Microsoft Edge、.NET Framework 4.x のある環境で確認しています。クリーン環境のCPU試験では、PC側のEdgeデータは約49 MB、タグ索引は約36 MBでした。使用状況により変わります。Windows版ZIPにはPython 3.12.10、Pillow、必要なVisual C++ランタイムが入っています。Python、PyTorch、ComfyUI、CUDA Toolkitの別途インストールは不要です。GPU用には対応するNVIDIA製GPUとドライバーが必要です。512 × 512なら空きVRAM 4 GiB以上が目安です。CUDAが使えない場合はCPUを選んでください。USBからの実行、補助プログラム、PC内のブラウザー接続、ダウンロードが制限されている環境では、CPUを選んでも使えないことがあります。Windows on ARMと他のOSは未検証です。

### 作例から試す

「作例」の10枚から1枚を選んで **「この設定を使う」** を押します。例えばシードを固定し、蝶の色だけを変えると違いを見比べられます。左端はLucを強度0.6で適用して実際に生成した画像です。

| 魔法の図書館 | 風船とロボット | 花屋の午後 | 雪山のふたり |
| --- | --- | --- | --- |
| ![本と青い蝶](readme/magic-library.webp) | ![風船を持つロボット](readme/balloons.webp) | ![花屋](readme/flowers.webp) | ![雪山](readme/snow.webp) |

### よく使う操作

- **タグ補完**　候補を選び、Tabで入力します。使う辞書は「設定」→「タグ補完」で選べます。
- **LoRA**　1本目は同梱のLucがオンで強度 **0.6**、2本目は **None** です。対応する `.safetensors` を `loras` に入れ、一覧を更新します。2本目を使うときは「＋ LoRAを追加」を押します。
- **画像形式**　初期値は **512 × 512、8ステップ、CFG 1.0、WebP品質70** です。JPEG、AVIF、可逆圧縮のPNGも選べます。共有用の画像に生成情報を埋め込みたくない場合は、生成前に設定でオフにしてください。
- **GPUメモリ**　初期設定では生成後に最大 **60秒** モデルを保持し、同じLoRAと強度での連続生成を速くします。早めにVRAMを空けたい場合は「詳細設定」で保持をオフにできます。

<details>
<summary>日本語でタグを検索した画面を見る</summary>

![日本語のキーワードと英語タグの補完候補](readme/tag-completion.png)

</details>

### 自動取得するモデルとエンジン

Anima Lite は画像モデルとテキストエンコーダーを量子化し、画像に戻す処理には軽量デコーダーを使います。初回は既存ファイルを探し、利用条件と残りの取得容量を表示します。**次のファイルを自分でダウンロードする必要はありません。** リンクから採用したファイルを確認できます。

| 役割 | 採用したファイルと取得元 | 取得量 |
| --- | --- | ---: |
| 画像を描くモデル | [Anima Turbo v1.2b Q4_K_M](https://huggingface.co/EternalDragon/Anima-Turbo-V1.2b-GGUF/blob/c292972999aa9017a626f6429193917079bd31af/anima-turbo-v1.2b-Q4_K_M.gguf) ・ `q4.gguf` | 1.624 GB |
| 指示を読み取るテキストエンコーダー（TE） | [Qwen3 0.6B Base Q2_K](https://huggingface.co/mradermacher/Qwen3-0.6B-Base-GGUF/blob/b8b11a6dbbb14c739e25018f3f77abac860c28f4/Qwen3-0.6B-Base.Q2_K.gguf) ・ `te.gguf` | 296 MB |
| 画像を復元する軽量デコーダー | [TAEHV](https://github.com/madebyollin/taehv/blob/9055eee0391548d1787938d040a161cbe396bf98/safetensors/taew2_1.safetensors) ・ `taew2_1.safetensors` | 22.6 MB |
| CPU用エンジン | [stable-diffusion.cpp f5917dd](https://github.com/leejet/stable-diffusion.cpp/releases/tag/master-1278-f5917dd) ・ CPU x64 | 20.7 MB |
| NVIDIA GPU用エンジン | [同じビルドのCUDA 12版とランタイム](https://github.com/leejet/stable-diffusion.cpp/releases/tag/master-1278-f5917dd) ・ 2ファイルの合計 | 1.009 GB |

**モデルは変更できますか？** この版ではモデル3点を固定しています。「参照先を追加」は同じファイルを見つけて再利用する機能です。別のモデルを同じ名前に変えてもハッシュが一致しないため使えません。変更できるのはCPU／GPU、LoRAと強度、プロンプト、解像度、シード、ステップ、CFGなどです。TEはプロンプトの処理に使うため、会話用LLMを別に起動する必要はありません。

#### モデルやVAEを選んで本格的に制作するには

[ComfyUI](https://github.com/Comfy-Org/ComfyUI) で [Anima公式のワークフロー](https://huggingface.co/circlestone-labs/Anima) を使う方法があります。Liteと同じTurbo版を量子化前の重みで試すなら、[Anima Turbo v1.2b](https://huggingface.co/circlestone-labs/Anima/blob/main/split_files/diffusion_models/anima-turbo-v1.2b.safetensors)（4.18 GB）、[Qwen3 0.6B Base](https://huggingface.co/circlestone-labs/Anima/blob/main/split_files/text_encoders/qwen_3_06b_base.safetensors)（1.19 GB）、通常の [Qwen-Image VAE](https://huggingface.co/circlestone-labs/Anima/blob/main/split_files/vae/qwen_image_vae.safetensors)（254 MB）の組み合わせが候補です。3点で約 **5.62 GB**、Liteの3点は約 **1.94 GB** です。これはファイル容量で、必要なVRAMの値とは異なります。この構成はComfyUI用で、Liteからは取得されません。

#### タグ補完と辞書の追加

プロンプトに「黒髪」や `black hair` と入力し、候補を選んで **Tab** を押すとタグを挿入できます。入力中の言葉を補う機能です。画像の内容を解析して自動でタグを付ける機能はありません。

同梱しているのは [asugonomi氏のv2.0 Lite版辞書](https://civitai.com/models/2018479?modelVersionId=3445111)、日本語訳と補足語です。CSVの構成と複数辞書の切り替えは [TagComplete-Neo-Multi-CSV](https://github.com/ukr8b3g-cmyk/TagComplete-Neo-Multi-CSV) に合わせています。Forgeの導入は不要です。手元の統合辞書を使うときは、`tags_merged_dedup.csv` を `app\tags\tag_files` に、`merged_translations_dedup.csv` を `app\tags\translation_files` に入れ、アプリを開き直してください。追加した辞書が対応するLite版より優先されます。アーティストとキャラクターの追加辞書は初期状態ではオフです。

### 生成速度

| 測定環境 | 最初の1枚 | モデル保持中の次の1枚 |
| --- | ---: | ---: |
| [RTX 5060 Ti・USB版＋PC側の既存モデル](readme/magic-library.webp) | 20.33秒 | 2.03秒 |
| [CPU・Windows Sandbox、メモリ8 GB、仮想GPU無効](readme/magic-library-cpu.webp) | 112.25秒 | 未測定 |

環境名をクリックすると実際の出力を開けます。初回セットアップとダウンロードを除き、各欄1回ずつの実測です。GPU試験では実行環境をUSBから、モデルをPCから読み込みました。CPUとGPUでは実行環境が異なります。[ほかの検査を並行していた以前のCPU試験](readme/cpu-release.webp) では同じ設定で186.25秒でした。シードを揃えても細部が変わることがあります。

**測定条件**　512 × 512、シード24402、8ステップ、CFG 1.0、Luc 0.6、2本目なし、WebP品質70。エンジンの記録ではLucの1,184項目中1,182項目が適用されました。

### 更新方法

更新版のZIPを新しいフォルダーに展開します。自分で追加したLoRAや辞書、持ち運び用のモデルとエンジンがあれば引き継いでください。生成前にデバイスと保存先を確認してください。

### ライセンスとクレジット

Anima Lite は個人が無償で公開する独立した操作画面です。Anima の名称は対応モデルを示すために使用しています。CircleStone Labs LLC や NVIDIA の公式製品・公認製品ではありません。

アプリ独自のコードと補足語には [MITライセンス](LICENSE) が適用されます。[同梱のLuc LoRA](licenses/Luc-LoRA.md) は作者が自作のAnima Lucなどから差分を抽出した派生物です。モデルと派生物は原則として非商用・非本番用途に限られます。生成画像は、規約と第三者の権利を守ったうえで商用にも利用できます。利用・再配布の前に [CircleStoneの条件](licenses/CircleStone.md)、[NVIDIAの条件](licenses/NVIDIA-Open-Model.txt)、[NOTICE](NOTICE.txt)、[その他の利用条件](THIRD_PARTY_NOTICES.md) を確認してください。

Built on NVIDIA Cosmos
