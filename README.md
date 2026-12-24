[日本語の説明へ](#日本語)

# Anima Lite

**An unofficial Windows x64 interface for Anima Turbo.** Generate illustrations on your own PC with an NVIDIA GPU or a CPU. Start with a built-in scene, edit its prompt with English or Japanese tag suggestions, and compare the results without leaving the window.

**[Download the Windows x64 ZIP](https://github.com/ukr8b3g-cmyk/Anima-Lite/releases/latest/download/Anima-Lite-Windows-x64.zip)** · [Release notes and SHA-256](https://github.com/ukr8b3g-cmyk/Anima-Lite/releases/latest) · [Licenses](THIRD_PARTY_NOTICES.md)

![English interface with a witch reading a book and a glowing blue butterfly](readme/anima-lite-en.png)

**v0.1.1** fixes the folder picker opening behind the app. The picker now stays above Anima Lite and accepts a typed path. You can run the extracted folder from USB. Python is included. See [USB setup](#can-i-run-it-from-a-usb-drive) before traveling offline.

## Your first image

1. Download **Anima-Lite-Windows-x64.zip** from the release assets. Extract the whole ZIP to a writable folder. Double-click **Anima Lite.exe** inside the **Anima Lite** folder. The interface opens in Microsoft Edge. The release bundles Python and Pillow. No separate Python, ComfyUI or Strata Chat installation is needed.
2. Check the device at the top of the window. To switch between **GPU (CUDA)** and **CPU**, select **Later**, change the device and reopen setup. Review the files found and the remaining download size. If you already have the models or engine, use **Add folder** to point to them. Files with matching checksums can be reused in place.
3. Read the model and Luc LoRA terms. If you agree, tick the box and select **Start setup**. Missing files download automatically and are checked against SHA-256. Choose **Later** to defer downloading, then **Review terms** to return.
4. Leave the first prompt as it is and click **Generate**. Click the image to enlarge it. Press Esc or click outside to close. **Open folder** takes you to your saved image.

The interface follows your browser language on first use. Switch between **English** and **日本語** in the setup dialog or at the top of the main window. Your choice is remembered.

<details>
<summary>First-run setup and file reuse</summary>

![English setup showing files, download size, terms and the setup button](readme/setup-en.png)

**Settings → Models and engine** lets you add, recheck or forget source folders. Forgetting a folder leaves the files intact. If a transfer stops, choose **Resume**. Once the selected device is ready, you can generate offline.

</details>

## How much space do I need?

| Windows x64 | CPU | NVIDIA GPU |
| --- | ---: | ---: |
| Windows release ZIP | 65.3 MB | 65.3 MB |
| App after extraction | 95.0 MB | 95.0 MB |
| Extra download on a fresh PC | 1.96 GB | 2.95 GB |
| App + models + unpacked engine | **2.09 GB** | **3.43 GB** |

Sizes are rounded decimal file sizes. The last row excludes the ZIP, temporary files, browser profile, dictionary index, caches and generated images. Reserve **6 GB free on the PC** for a fresh setup. With both engines, the three models are shared and the app plus assets total about **3.49 GB**.

## Can I run it from a USB drive?

**Yes, on a compatible Windows PC.** Choose an online or offline setup for the next PC.

- **Online at the destination** — Copy the extracted **Anima Lite** folder to USB. On the next PC the app checks existing files, then downloads missing components after you agree. By default these files go to that PC’s `%LOCALAPPDATA%\AnimaLiteStandalone`.
- **Offline at the destination** — Prepare the device you plan to use while online. Close the app. From the location above, copy the **models** and **engines** folders next to **Anima Lite.exe** as shown below. If setup reused files from another location, check **Settings → Models and engine** for the actual paths. Copy only the matching files and the complete engine folder, including notices. Keep the original folders on your first PC.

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
      cpu/       (CPU)
      gpu/       (NVIDIA CUDA)
```

Only the engine for your chosen device is required. If unsure about the next PC, prepare **CPU**. On first launch there, select that device and confirm the files are found with **No download required**. Read and accept the terms on that PC. If any files are missing, use **Add folder** or finish setup online. These instructions are for your own devices. Check the licenses before sharing downloaded files with others.

**What stays on the PC?** Settings, history, the Edge profile and the dictionary index use the Windows user profile. Images default to `%USERPROFILE%\Pictures\Anima Lite`. To take images with you, open **Settings → Image output → Change**, choose a writable USB folder and save settings. Check the path again if the drive letter changes. Close the app before removing the drive.

**Compatibility** — Tested on Windows 11 x64 with Microsoft Edge and .NET Framework 4.x. A clean CPU setup created about 49 MB of Edge profile data and a 36 MB tag index on the test PC. These sizes vary. The Windows ZIP includes Python 3.12.10, Pillow and the required Visual C++ runtime files. You do not need to install Python, PyTorch, ComfyUI or a CUDA toolkit. The GPU option requires a compatible NVIDIA card and driver. Allow at least 4 GiB of free VRAM for 512 × 512. Use CPU if CUDA is unavailable. A managed PC may block USB executables, helper processes, local browser connections or downloads. The CPU option does not bypass those policies. Other operating systems and Windows on ARM have not been tested.

## Try a scene

Choose one of the ten **Examples** and select **Use settings**. Change one detail, such as the color of the butterfly, and keep the same seed to compare the result. The first image below was generated with Luc at 0.6. The other three illustrate more scenes in the gallery.

| Magic library | Balloons and a robot | Afternoon at the florist | Snowy mountains |
| --- | --- | --- | --- |
| ![Magic library](readme/magic-library.webp) | ![Robot with balloons](readme/balloons.webp) | ![Flower shop](readme/flowers.webp) | ![Two people in snow](readme/snow.webp) |

## Controls

- **Prompt** — Type a word and press Tab to accept a tag. Open **Settings → Tag completion** to choose dictionaries.
- **LoRA** — Luc starts enabled at **0.6**. Slot 2 starts at **None**. Place compatible `.safetensors` files in `loras`, refresh the list and choose **+ Add LoRA** for a second adapter.
- **Output** — Defaults are **512 × 512**, **8 steps**, **CFG 1.0** and **WebP quality 70**. JPEG, AVIF and lossless PNG are available. You can disable embedded generation details in Settings before sharing.
- **GPU memory** — By default the engine can keep the GPU model for **60 seconds** after generation. Keep the same adapters and strengths for faster repeat runs. Turn retention off in **Advanced** to release VRAM sooner.

<details>
<summary>See Japanese tag search in the English interface</summary>

![Japanese tag lookup and selectable suggestions in the English UI](readme/tag-completion-en.png)

</details>

## What gets downloaded?

Anima Lite pairs a quantized image model with a small text encoder and a lightweight decoder. On first setup it checks local files, shows the remaining download size and asks for consent. **You do not need to download the following files by hand.** The links identify the exact components.

| Component | File and source | Download |
| --- | --- | ---: |
| Image model | [Anima Turbo v1.2b Q4_K_M](https://huggingface.co/EternalDragon/Anima-Turbo-V1.2b-GGUF/blob/c292972999aa9017a626f6429193917079bd31af/anima-turbo-v1.2b-Q4_K_M.gguf) · `q4.gguf` | 1.624 GB |
| Text encoder (TE) | [Qwen3 0.6B Base Q2_K](https://huggingface.co/mradermacher/Qwen3-0.6B-Base-GGUF/blob/b8b11a6dbbb14c739e25018f3f77abac860c28f4/Qwen3-0.6B-Base.Q2_K.gguf) · `te.gguf` | 296 MB |
| Decoder | [TAEHV](https://github.com/madebyollin/taehv/blob/9055eee0391548d1787938d040a161cbe396bf98/safetensors/taew2_1.safetensors) · `taew2_1.safetensors` | 22.6 MB |
| CPU engine | [stable-diffusion.cpp f5917dd](https://github.com/leejet/stable-diffusion.cpp/releases/tag/master-1278-f5917dd) · CPU x64 | 20.7 MB |
| NVIDIA engine | [Same build, CUDA 12 and runtime](https://github.com/leejet/stable-diffusion.cpp/releases/tag/master-1278-f5917dd) · two archives | 1.009 GB |

**Can I swap models?** This version uses a fixed set of three model files. **Add folder** finds matching copies by file hash. Renaming another checkpoint will not make it compatible. You can change the device, LoRAs and their strengths, prompt, resolution, seed, steps and CFG. The text encoder interprets the prompt locally without a separate chat model.

### For larger workflows

For more control over the model or fine details, try the [official Anima workflow](https://huggingface.co/circlestone-labs/Anima) in [ComfyUI](https://github.com/Comfy-Org/ComfyUI). To keep the same Turbo variant, use [Anima Turbo v1.2b](https://huggingface.co/circlestone-labs/Anima/blob/main/split_files/diffusion_models/anima-turbo-v1.2b.safetensors) (4.18 GB), [Qwen3 0.6B Base](https://huggingface.co/circlestone-labs/Anima/blob/main/split_files/text_encoders/qwen_3_06b_base.safetensors) (1.19 GB) and the full [Qwen-Image VAE](https://huggingface.co/circlestone-labs/Anima/blob/main/split_files/vae/qwen_image_vae.safetensors) (254 MB). The three files total about **5.62 GB**, compared with **1.94 GB** in Lite. These are file sizes, not VRAM requirements. This alternative runs separately and is never downloaded by Lite.

### Tag completion and dictionaries

Try typing `黒髪` or `black hair` in the prompt, then press **Tab** to insert a suggestion. This is text completion. It does not automatically label an uploaded image.

The release includes [asugonomi’s v2.0 Lite dictionary](https://civitai.com/models/2018479?modelVersionId=3445111), Japanese translations and supplemental terms. The CSV layout and multi-dictionary controls follow [TagComplete-Neo-Multi-CSV](https://github.com/ukr8b3g-cmyk/TagComplete-Neo-Multi-CSV). No Forge installation is required. To use your own merged lists, place `tags_merged_dedup.csv` in `app\tags\tag_files` and `merged_translations_dedup.csv` in `app\tags\translation_files`. Reopen the app. Each matching CSV takes priority over its Lite counterpart. The extra artist and character lists start off.

## Generation speed

| Test environment | First image | Next image with the model retained |
| --- | ---: | ---: |
| [RTX 5060 Ti, USB app and existing files on the PC](readme/magic-library.webp) | 20.33 s | 2.03 s |
| [CPU, clean Windows Sandbox with 8 GB RAM and virtual GPU off](readme/magic-library-cpu.webp) | 112.25 s | Not measured |

Select a device name to see its output. One run per timing, excluding setup and downloads. The GPU test used the runtime on the USB drive and model files on the host PC. CPU and GPU runs used different environments. In an [earlier CPU run](readme/cpu-release.webp) with other checks in progress, the same settings took 186.25 s. The same seed can still produce small visual differences.

**Settings used** — 512 × 512, seed 24402, 8 steps, CFG 1.0, Luc 0.6, slot 2 None, WebP 70. The engine reported 1,182 of 1,184 Luc entries applied.

## Updating

Extract the new ZIP into a fresh folder. Bring over only your own LoRAs, optional dictionaries and any portable model and engine folders. Check the device and output path before generating.

## License and attribution

This independent interface is provided free of charge. “Anima” identifies the supported model. CircleStone Labs LLC and NVIDIA have not endorsed this project.

The [MIT license](LICENSE) covers the original application code and supplemental vocabulary. The bundled [Luc LoRA](licenses/Luc-LoRA.md) is a modified derivative extracted by the author from their own Anima Luc work. The model and its derivatives are generally limited to non-commercial, non-production use. Outputs may be used commercially subject to the license and third-party rights. Review the [CircleStone license](licenses/CircleStone.md), [NVIDIA terms](licenses/NVIDIA-Open-Model.txt), [NOTICE](NOTICE.txt) and [third-party notices](THIRD_PARTY_NOTICES.md) before use or redistribution.

Built on NVIDIA Cosmos

---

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
