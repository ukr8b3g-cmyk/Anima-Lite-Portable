[日本語の説明へ](#日本語)

# Anima Lite Portable

**An unofficial Windows x64 interface for Anima Turbo.** Generate illustrations on your own PC with an NVIDIA GPU or a CPU. Start with a built-in scene, edit its prompt with English or Japanese tag suggestions, and compare the results without leaving the window.

**v0.3.0 · Portable from the start.** Setup prepares both CPU and NVIDIA GPU engines in the same folder. You no longer need to create a separate offline copy.

**[Download the Windows x64 ZIP](https://github.com/ukr8b3g-cmyk/Anima-Lite-Portable/releases/latest/download/Anima-Lite-Portable-Windows-x64.zip)** · [Release notes and SHA-256](https://github.com/ukr8b3g-cmyk/Anima-Lite-Portable/releases/latest) · [Licenses](THIRD_PARTY_NOTICES.md)

![English interface with a witch reading a book and a glowing blue butterfly](readme/anima-lite-en.png)

The same folder works on your PC or a USB drive. The app detects a compatible NVIDIA GPU at startup and uses the CPU if none is available. The GPU or CPU label at the top shows what the app is using.

## Your first image

1. **Already have a prepared folder?** Copy the whole folder to a writable location and go to step 2. **Starting from the small release ZIP?** On a connected PC, right-click the ZIP and choose **Extract All**. Do not launch from inside the ZIP.
2. Double-click **`Anima Lite Portable.exe`**. Use the language button at the top to switch between English and Japanese.
3. If **Set up image generation** appears, check the download size and read the license terms. If you agree, tick the box and choose **Start setup**. The app prepares the models and both engines in this folder. **No download required** means you can continue offline. If the app is already ready, go straight to step 4.

![First launch with no matching files, showing the total download and consent checkbox](readme/setup-en.png)

4. Leave the sample prompt in place and click **Generate** at the bottom left. The generated image replaces the example on the right. CPU generation may take a few minutes.
5. Click **Open folder** at the top right to find your image. The default is `Images` beside the executable. The button opens the current output folder even after restarting.

## Take it to another PC

1. Click the gear at the top right. Check that **Models and engine** says **Ready**. Click **Open app folder**. The example below uses `U:\Anima Lite Portable`.
2. Close the app and wait a few seconds. Go up one level in File Explorer and copy the **entire Anima Lite Portable folder** to a USB drive or another PC. The executable needs its neighboring files.
3. Open the same `Anima Lite Portable.exe` at the destination. The prepared folder works offline without another setup. Close the app before ejecting the drive.

![Settings with the app folder button, readiness and image output location](readme/offline-en.png)

**To keep images with the app**, choose **Local Images folder** under **Image output**, then scroll down and click **Save settings**. Pictures saved to **Pictures on this PC** or another external folder stay there. Changes apply to future images.

**Privacy** — The `Data` folder contains settings, history and an Edge profile. Check personal data, added LoRAs and licenses before sharing the folder. Windows and drivers may also keep records on the PC.

## Space and system requirements

- The Windows x64 ZIP is about 66 MB, or 96 MB extracted. A fresh setup downloads about 2.97 GB and the prepared folder takes **about 3.49 GB** before images, history and caches. Allow 6 GB of free space for setup. An 8 GB or larger USB drive is recommended.
- Intended for Windows 11 x64 with Microsoft Edge and .NET Framework 4.x. Python and runtime libraries are included. No separate Python, PyTorch, ComfyUI or CUDA Toolkit installation is required. Restrictions on removable apps, write access or loopback connections may prevent startup.
- GPU acceleration requires a compatible NVIDIA GPU and driver. About 4 GiB of free VRAM is a guideline for 512 × 512. If GPU memory runs out, reduce the image size or wait for other GPU tasks to finish.

## Try a scene

Select **Examples** to preview ten scenes. Choose **Use example** to load the scene settings or **Use prompt only** to keep your own settings. Double-click a thumbnail to apply the settings directly. **Undo** restores your input.

![Example picker showing the prompt and settings for a built-in scene](readme/examples-en.png)

| Magic library | Balloons and a robot | Afternoon at the florist | Snowy mountains |
| --- | --- | --- | --- |
| ![Magic library](readme/magic-library.webp) | ![Robot with balloons](readme/balloons.webp) | ![Flower shop](readme/flowers.webp) | ![Two people in snow](readme/snow.webp) |

## Controls

- **Prompt** — Type a word and press Tab to accept a tag. Open **Settings → Tag completion** to choose dictionaries.
- **LoRA** — Luc starts enabled at **0.6**. Slot 2 starts at **None**. Place compatible `.safetensors` files in `loras`, refresh the list and choose **+ Add LoRA** for a second adapter.
- **Output** — Defaults are **512 × 512**, **8 steps**, **CFG 1.0** and **WebP quality 70**. JPEG, AVIF and lossless PNG are available. You can disable embedded generation details in Settings before sharing.
- **Resolution** — Enter width and height in multiples of 16, starting at 16. The presets are shortcuts. You can enter **1024 × 1344** or another size above 1024. Available memory, the engine and the output format determine which sizes work.
- **VRAM** — v0.2.1 removes the fixed VRAM cap and the GPU utilization check that could block a job. Decoding the final image can require extra memory even after the last step. If allocation fails, reduce the dimensions, or free VRAM.
- **Repeat runs** — In **Advanced**, enable **Keep the model in GPU memory**. This also works with custom steps and CFG. The default retention time is **60 seconds**. Change it in Settings or turn retention off to free VRAM after generation. Changes to steps, CFG or LoRA can trigger a reload.

On an RTX 5060 Ti, **1024 × 1344** took **26.39 s** on the first run and **9.03 s** on the next with the model still loaded. This was one pair of local PNG renders using the library example, seed 24402, Luc 0.6, 8 steps and CFG 1.0. Both matched the standalone engine output pixel for pixel. Times vary by PC and storage.

<details>
<summary>See tag suggestions in the English interface</summary>

![English tag lookup and Japanese translations in the English UI](readme/tag-completion-en.png)

</details>

## What gets downloaded?

Anima Lite Portable pairs a quantized image model with a small text encoder and a lightweight decoder. On first setup it checks local files, shows the remaining download size and asks for consent. **You do not need to download the following files by hand.** The links identify the exact components.

| Component | File and source | Download |
| --- | --- | ---: |
| Image model | [Anima Turbo v1.2b Q4_K_M](https://huggingface.co/EternalDragon/Anima-Turbo-V1.2b-GGUF/blob/c292972999aa9017a626f6429193917079bd31af/anima-turbo-v1.2b-Q4_K_M.gguf) · `q4.gguf` | 1.624 GB |
| Text encoder (TE) | [Qwen3 0.6B Base Q2_K](https://huggingface.co/mradermacher/Qwen3-0.6B-Base-GGUF/blob/b8b11a6dbbb14c739e25018f3f77abac860c28f4/Qwen3-0.6B-Base.Q2_K.gguf) · `te.gguf` | 296 MB |
| Decoder | [TAEHV](https://github.com/madebyollin/taehv/blob/9055eee0391548d1787938d040a161cbe396bf98/safetensors/taew2_1.safetensors) · `taew2_1.safetensors` | 22.6 MB |
| CPU engine | [stable-diffusion.cpp f5917dd](https://github.com/leejet/stable-diffusion.cpp/releases/tag/master-1278-f5917dd) · CPU x64 | 20.7 MB |
| NVIDIA engine | [Same build, CUDA 12 and runtime](https://github.com/leejet/stable-diffusion.cpp/releases/tag/master-1278-f5917dd) · two archives | 1.009 GB |

**Can I swap models?** This version uses a fixed set of three model files. Renaming another checkpoint will not make it compatible. You can change LoRAs and their strengths, prompt, resolution, seed, steps and CFG. The text encoder interprets the prompt locally without a separate chat model.

### For larger workflows

For more control over the model or fine details, try the [official Anima workflow](https://huggingface.co/circlestone-labs/Anima) in [ComfyUI](https://github.com/Comfy-Org/ComfyUI). To keep the same Turbo variant, use [Anima Turbo v1.2b](https://huggingface.co/circlestone-labs/Anima/blob/main/split_files/diffusion_models/anima-turbo-v1.2b.safetensors) (4.18 GB), [Qwen3 0.6B Base](https://huggingface.co/circlestone-labs/Anima/blob/main/split_files/text_encoders/qwen_3_06b_base.safetensors) (1.19 GB) and the full [Qwen-Image VAE](https://huggingface.co/circlestone-labs/Anima/blob/main/split_files/vae/qwen_image_vae.safetensors) (254 MB). The three files total about **5.62 GB**, compared with **1.94 GB** in Lite. These are file sizes, not VRAM requirements. This alternative runs separately and is never downloaded by Lite.

### Tag completion and dictionaries

Try typing `黒髪` or `black hair` in the prompt, then press **Tab** to insert a suggestion. This is text completion. It does not automatically label an uploaded image.

The release includes [asugonomi’s v2.0 Lite dictionary](https://civitai.com/models/2018479?modelVersionId=3445111), Japanese translations and supplemental terms. The CSV layout and multi-dictionary controls follow [TagComplete-Neo-Multi-CSV](https://github.com/ukr8b3g-cmyk/TagComplete-Neo-Multi-CSV). No Forge installation is required. To use your own merged lists, place `tags_merged_dedup.csv` in `app\tags\tag_files` and `merged_translations_dedup.csv` in `app\tags\translation_files`. Reopen the app. Each matching CSV takes priority over its Lite counterpart. The extra artist and character lists start off.

## Generation speed

| Test environment | First image | Next image with the model retained |
| --- | ---: | ---: |
| [RTX 5060 Ti, earlier version](readme/magic-library.webp) | 20.00 s | 1.97 s |
| [CPU, clean Windows Sandbox with 8 GB RAM and virtual GPU off](readme/magic-library-cpu.webp) | 130.08 s | Not measured |

Select a device name to see its output. One run per timing, excluding setup and downloads. Both v0.2.0 copies ran from local storage with their own models and engines. The Sandbox had networking disabled. CPU and GPU runs used different environments. In an [earlier CPU run](readme/cpu-release.webp) with other checks in progress, the same settings took 186.25 s. The same seed can still produce small visual differences.

**Settings used** — 512 × 512, seed 24402, 8 steps, CFG 1.0, Luc 0.6, slot 2 None, WebP 70. The engine reported 1,182 of 1,184 Luc entries applied.

## Updates and recovery

Close the app and merge the new ZIP's app folder into the existing one. Keep `Data`, `Images`, `models` and `engines`. Earlier PC-local settings and images stay in place. Setup can copy matching files from `%LOCALAPPDATA%\AnimaLiteStandalone`.

If setup stops, check network access, free space and write permissions, then click **Resume**. To verify files, open the gear → **Models and engine → Check again**. Connect to the internet if a missing file cannot be found locally.

## License and attribution

This independent interface is provided free of charge. “Anima” identifies the supported model. CircleStone Labs LLC and NVIDIA have not endorsed this project.

The [MIT license](LICENSE) covers the original application code and supplemental vocabulary. The bundled [Luc LoRA](licenses/Luc-LoRA.md) is a modified derivative extracted by the author from their own Anima Luc work. The model and its derivatives are generally limited to non-commercial, non-production use. Outputs may be used commercially subject to the license and third-party rights. Review the [CircleStone license](licenses/CircleStone.md), [NVIDIA terms](licenses/NVIDIA-Open-Model.txt), [NOTICE](NOTICE.txt) and [third-party notices](THIRD_PARTY_NOTICES.md) before use or redistribution.

Built on NVIDIA Cosmos

---

## 日本語

**Anima Lite Portable は、Windowsで Anima Turbo を使うための非公式UIです。** NVIDIAのGPUでもCPUでも、このPCでイラストを生成できます。作例を選び、日本語でタグを探してプロンプトを書き換え、結果を見比べられます。

**v0.3.0 は最初からポータブルです。** 初回の準備でCPU・GPUの両方が揃います。「オフライン版を作成」という手順はなくなりました。

**[Windows x64 版 ZIP をダウンロード](https://github.com/ukr8b3g-cmyk/Anima-Lite-Portable/releases/latest/download/Anima-Lite-Portable-Windows-x64.zip)** ・ [リリースとSHA-256](https://github.com/ukr8b3g-cmyk/Anima-Lite-Portable/releases/latest) ・ [利用条件とクレジット](THIRD_PARTY_NOTICES.md)

![日本語のメイン画面。魔法の図書館で本を読む魔法使いと青い蝶](readme/anima-lite.png)

このPCだけでも、USBメモリに入れても使えます。対応するNVIDIA GPUがあればGPU、なければCPUで起動します。右上の「GPU」「CPU」は現在の動作表示です。

### 最初の1枚を作る

1. **準備済みのフォルダーを受け取った場合**は、書き込みできる場所にフォルダーごとコピーして、手順2へ。**小さな配布ZIPから始める場合**は、ネットにつながるPCでZIPを右クリックして「すべて展開」を選びます。ZIPの中から直接起動しないでください。
2. フォルダー内の **`Anima Lite Portable.exe`** をダブルクリックします。右上で表示を日本語・英語に変更できます。
3. 初回に「画像生成の準備」が出たら、追加取得の容量と利用条件を確認します。同意する場合はチェックを入れ、**「準備を開始」** を押します。必要なモデルと両方のエンジンがこのフォルダーに揃います。「追加ダウンロードなし」と出れば、オフラインで進められます。すでに準備完了なら手順4へ。

![初回の確認画面。必要なファイルがない場合の追加取得量と同意欄](readme/setup.png)

4. 最初は作例のまま左下の **「画像を生成」** を押します。右側が「作例」から生成結果に変わります。CPUでは数分かかる場合があります。
5. **右上の「保存先を開く」** を押すと画像が見つかります。初期保存先は本体と同じ場所の `Images` です。再起動後もこのボタンで現在の保存先を開けます。

### 別のPCに持っていく

1. 右上の歯車を押し、「モデルとエンジン」が **準備完了** になっていることを確認します。**「本体フォルダーを開く」** を押します。下の画面では `U:\Anima Lite Portable` が本体の場所です。
2. アプリを閉じて数秒待ち、エクスプローラーで1つ上の階層に戻ります。**Anima Lite Portable フォルダー全体**をUSBメモリや別のPCへコピーします。実行ファイルだけでは動きません。
3. 移動先で同じ `Anima Lite Portable.exe` を開きます。準備済みならネット接続も再設定も不要です。USBメモリを取り外す前にアプリを閉じてください。

![歯車の設定画面。本体と画像の場所をそれぞれ確認できます](readme/offline.png)

**画像も持ち歩くには**　設定の「画像の保存」で「本体内の Images」を選び、下までスクロールして「設定を保存」を押します。「このPCのピクチャ」や別の場所を指定した画像は、フォルダーをコピーしても移りません。保存先の変更は次の画像から適用されます。

**プライバシー**　設定・履歴・Edgeのプロファイルは `Data` に入ります。ほかの人に渡す前に画像、入力履歴、追加したLoRAや利用条件を確認してください。Windowsやドライバーの記録がPCに残る場合もあります。

### 容量と動作条件

- Windows x64用のZIPは約66 MB、展開直後は約96 MBです。すべて初めて取得する場合の通信量は約2.97 GB、準備後のフォルダーは **約3.49 GB** です。画像・履歴・キャッシュは別です。作業用に空き6 GB以上、USBメモリは8 GB以上が目安です。
- Windows 11 x64、Microsoft Edge、.NET Framework 4.x を想定しています。Pythonと必要なランタイムは同梱しています。Python、PyTorch、ComfyUI、CUDA Toolkitの追加インストールは不要です。書き込みやUSBからの実行、ローカル接続が制限されたPCでは起動できない場合があります。
- GPUを使うには対応するNVIDIA製GPUとドライバーが必要です。512 × 512なら空きVRAM約4 GiBが目安です。生成中にVRAM不足になった場合は解像度を下げるか、ほかのGPU処理が終わってから再試行してください。

### 作例から試す

「作例」を押して10枚の一覧を開きます。1枚選んで「この作例を使う」か「プロンプトだけ使う」を押します。サムネイルをダブルクリックすると設定を反映します。「元に戻す」で直前の入力に戻せます。

![作例の一覧。プロンプトと設定を選べる画面](readme/examples.png)

| 魔法の図書館 | 風船とロボット | 花屋の午後 | 雪山のふたり |
| --- | --- | --- | --- |
| ![本と青い蝶](readme/magic-library.webp) | ![風船を持つロボット](readme/balloons.webp) | ![花屋](readme/flowers.webp) | ![雪山](readme/snow.webp) |

### よく使う操作

- **タグ補完**　候補を選び、Tabで入力します。使う辞書は「設定」→「タグ補完」で選べます。
- **LoRA**　1本目は同梱のLucがオンで強度 **0.6**、2本目は **None** です。対応する `.safetensors` を `loras` に入れ、一覧を更新します。2本目を使うときは「＋ LoRAを追加」を押します。
- **画像形式**　初期値は **512 × 512、8ステップ、CFG 1.0、WebP品質70** です。JPEG、AVIF、可逆圧縮のPNGも選べます。共有用の画像に生成情報を埋め込みたくない場合は、生成前に設定でオフにしてください。
- **解像度**　幅と高さには16以上の16の倍数を入力します。プリセットにない **1024 × 1344** など、片辺が1024を超えるサイズも指定できます。実際に生成・保存できるサイズは空きメモリ、エンジン、保存形式によって変わります。
- **VRAM**　v0.2.1で固定のVRAM上限と、GPU使用率で生成を止める判定を撤廃しました。最終ステップの後に画像を復元する際もメモリを使います。メモリを確保できない場合は、解像度を下げるか、VRAMを空けてください。
- **連続生成**　「詳細設定」の「生成後もGPUモデルを保持」は、ステップ数やCFGを自分で指定した場合も使えます。保持時間の初期値は **60秒** で、設定から変更できます。すぐにVRAMを解放したい場合は保持をオフにします。ステップ数、CFG、LoRAを切り替えると、再読み込みが発生することがあります。

RTX 5060 Tiで **1024 × 1344** を生成したところ、**初回26.39秒、モデル保持中の2枚目は9.03秒** でした。図書館の作例を使い、シード24402、Luc 0.6、8ステップ、CFG 1.0、PNGで各1回測定しました。2枚ともエンジン単体の出力と画素が一致しました。所要時間はPCや保存先によって変わります。

<details>
<summary>日本語でタグを検索した画面を見る</summary>

![日本語のキーワードと英語タグの補完候補](readme/tag-completion.png)

</details>

### 自動取得するモデルとエンジン

Anima Lite Portable は画像モデルとテキストエンコーダーを量子化し、画像に戻す処理には軽量デコーダーを使います。初回は既存ファイルを探し、利用条件と残りの取得容量を表示します。**次のファイルを自分でダウンロードする必要はありません。** リンクから採用したファイルを確認できます。

| 役割 | 採用したファイルと取得元 | 取得量 |
| --- | --- | ---: |
| 画像を描くモデル | [Anima Turbo v1.2b Q4_K_M](https://huggingface.co/EternalDragon/Anima-Turbo-V1.2b-GGUF/blob/c292972999aa9017a626f6429193917079bd31af/anima-turbo-v1.2b-Q4_K_M.gguf) ・ `q4.gguf` | 1.624 GB |
| 指示を読み取るテキストエンコーダー（TE） | [Qwen3 0.6B Base Q2_K](https://huggingface.co/mradermacher/Qwen3-0.6B-Base-GGUF/blob/b8b11a6dbbb14c739e25018f3f77abac860c28f4/Qwen3-0.6B-Base.Q2_K.gguf) ・ `te.gguf` | 296 MB |
| 画像を復元する軽量デコーダー | [TAEHV](https://github.com/madebyollin/taehv/blob/9055eee0391548d1787938d040a161cbe396bf98/safetensors/taew2_1.safetensors) ・ `taew2_1.safetensors` | 22.6 MB |
| CPU用エンジン | [stable-diffusion.cpp f5917dd](https://github.com/leejet/stable-diffusion.cpp/releases/tag/master-1278-f5917dd) ・ CPU x64 | 20.7 MB |
| NVIDIA GPU用エンジン | [同じビルドのCUDA 12版とランタイム](https://github.com/leejet/stable-diffusion.cpp/releases/tag/master-1278-f5917dd) ・ 2ファイルの合計 | 1.009 GB |

**モデルは変更できますか？** この版ではモデル3点を固定しています。別のモデルを同じ名前に変えてもハッシュが一致しないため使えません。変更できるのはLoRAと強度、プロンプト、解像度、シード、ステップ、CFGなどです。TEはプロンプトの処理に使うため、会話用LLMを別に起動する必要はありません。

#### モデルやVAEを選んで本格的に制作するには

[ComfyUI](https://github.com/Comfy-Org/ComfyUI) で [Anima公式のワークフロー](https://huggingface.co/circlestone-labs/Anima) を使う方法があります。Liteと同じTurbo版を量子化前の重みで試すなら、[Anima Turbo v1.2b](https://huggingface.co/circlestone-labs/Anima/blob/main/split_files/diffusion_models/anima-turbo-v1.2b.safetensors)（4.18 GB）、[Qwen3 0.6B Base](https://huggingface.co/circlestone-labs/Anima/blob/main/split_files/text_encoders/qwen_3_06b_base.safetensors)（1.19 GB）、通常の [Qwen-Image VAE](https://huggingface.co/circlestone-labs/Anima/blob/main/split_files/vae/qwen_image_vae.safetensors)（254 MB）の組み合わせが候補です。3点で約 **5.62 GB**、Liteの3点は約 **1.94 GB** です。これはファイル容量で、必要なVRAMの値とは異なります。この構成はComfyUI用で、Liteからは取得されません。

#### タグ補完と辞書の追加

プロンプトに「黒髪」や `black hair` と入力し、候補を選んで **Tab** を押すとタグを挿入できます。入力中の言葉を補う機能です。画像の内容を解析して自動でタグを付ける機能はありません。

同梱しているのは [asugonomi氏のv2.0 Lite版辞書](https://civitai.com/models/2018479?modelVersionId=3445111)、日本語訳と補足語です。CSVの構成と複数辞書の切り替えは [TagComplete-Neo-Multi-CSV](https://github.com/ukr8b3g-cmyk/TagComplete-Neo-Multi-CSV) に合わせています。Forgeの導入は不要です。手元の統合辞書を使うときは、`tags_merged_dedup.csv` を `app\tags\tag_files` に、`merged_translations_dedup.csv` を `app\tags\translation_files` に入れ、アプリを開き直してください。追加した辞書が対応するLite版より優先されます。アーティストとキャラクターの追加辞書は初期状態ではオフです。

### 生成速度

| 測定環境 | 最初の1枚 | モデル保持中の次の1枚 |
| --- | ---: | ---: |
| [RTX 5060 Ti・旧版での測定](readme/magic-library.webp) | 20.00秒 | 1.97秒 |
| [CPU・Windows Sandbox、メモリ8 GB、仮想GPU無効](readme/magic-library-cpu.webp) | 130.08秒 | 未測定 |

環境名をクリックすると実際の出力を開けます。初回セットアップとダウンロードを除き、各欄1回ずつの実測です。いずれもv0.2.0のオフライン版をローカルディスクに置き、同じフォルダー内のモデルとエンジンを使いました。Sandboxはネット接続も無効です。CPUとGPUでは実行環境が異なります。[ほかの検査を並行していた以前のCPU試験](readme/cpu-release.webp) では同じ設定で186.25秒でした。シードを揃えても細部が変わることがあります。

**測定条件**　512 × 512、シード24402、8ステップ、CFG 1.0、Luc 0.6、2本目なし、WebP品質70。エンジンの記録ではLucの1,184項目中1,182項目が適用されました。

### 更新と再開

アプリを閉じて、新しいZIPの中の同名フォルダーを既存のフォルダーに重ねて展開します。既存の `Data`、`Images`、`models`、`engines` は消さずに残します。以前のPC側の設定や画像は自動移動しません。旧版の `%LOCALAPPDATA%\AnimaLiteStandalone` に一致するモデルなどがあれば、準備時にコピーして再利用します。

途中で止まったら、接続・空き容量・書き込み権限を確認して「再開」を押します。ファイルの確認は歯車 →「モデルとエンジン」→「再確認」からできます。足りないファイルがあり、手元にも見つからない場合はネット接続が必要です。

### ライセンスとクレジット

Anima Lite Portable は個人が無償で公開する独立した操作画面です。Anima の名称は対応モデルを示すために使用しています。CircleStone Labs LLC や NVIDIA の公式製品・公認製品ではありません。

アプリ独自のコードと補足語には [MITライセンス](LICENSE) が適用されます。[同梱のLuc LoRA](licenses/Luc-LoRA.md) は作者が自作のAnima Lucなどから差分を抽出した派生物です。モデルと派生物は原則として非商用・非本番用途に限られます。生成画像は、規約と第三者の権利を守ったうえで商用にも利用できます。利用・再配布の前に [CircleStoneの条件](licenses/CircleStone.md)、[NVIDIAの条件](licenses/NVIDIA-Open-Model.txt)、[NOTICE](NOTICE.txt)、[その他の利用条件](THIRD_PARTY_NOTICES.md) を確認してください。

Built on NVIDIA Cosmos
