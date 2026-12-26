[日本語の説明へ](#日本語)

# Anima Lite Portable

**An unofficial Windows x64 interface for Anima Turbo.** Generate illustrations on your own PC with an NVIDIA GPU or a CPU. Start with a built-in scene, edit its prompt with English or Japanese tag suggestions, and compare the results without leaving the window.

**[Download the Windows x64 ZIP](https://github.com/ukr8b3g-cmyk/Anima-Lite-Portable/releases/latest/download/Anima-Lite-Portable-Windows-x64.zip)** · [Release notes and SHA-256](https://github.com/ukr8b3g-cmyk/Anima-Lite-Portable/releases/latest) · [Licenses](THIRD_PARTY_NOTICES.md)

![English interface with a witch reading a book and a glowing blue butterfly](readme/anima-lite-en.png)

**v0.2.2** · One Windows ZIP covers both CPU and NVIDIA GPU. Python is included. For a PC without internet access, [prepare an offline copy](#can-i-run-it-from-a-usb-drive) with models and engines before you travel.

## Your first image

1. Extract the entire release ZIP to a writable folder. Run **Anima Lite Portable.exe**. Microsoft Edge opens the interface. You do not need a separate Python, ComfyUI or Strata Chat installation.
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

Download **one ZIP (66 MB)** and extract it (**96 MB**). The ZIP contains the app, its runtime, the Luc LoRA and tag dictionaries. The app fetches missing models and engines. The three rows below are choices in **Create offline copy** in the same app.

| Offline configuration | Extra download from scratch | Folder ready to use |
| --- | ---: | ---: |
| CPU + GPU (default) | 2.97 GB | **3.49 GB** |
| CPU only | 1.96 GB | **2.09 GB** |
| NVIDIA GPU only | 2.95 GB | **3.43 GB** |

The two engines share the same three models. **CPU + GPU** adds about 55 MB to the GPU copy and lets you switch to CPU on a PC without CUDA. Allow **6 GB free on the setup PC** and use **an 8 GB USB drive or larger** for updates and images. Sizes are rounded decimal totals for the files. Extra LoRAs, profile, index, temporary files and your images need additional space.

## Can I run it from a USB drive?

Yes. Prepare the drive once while online, or reuse matching local files. Copying the release ZIP alone leaves the models and engines behind.

1. After reviewing and accepting the terms, click the gear at the top right and choose **Create offline copy**. Keep **CPU + GPU** (default) for a single folder with both engines. After launch, use the top-right **Rendering device** menu to choose **CPU** or **GPU (CUDA)**. Select **CPU** or **NVIDIA GPU** during creation if you only need one engine. You can prepare a GPU copy on a CPU-only PC.
2. Select **Browse** and choose the USB drive or a writable parent folder. For an update, select the existing app folder with the destination app closed.
3. Leave **Fully portable mode** on to keep your data with the app. **Include extra LoRAs** is on by default. Clear it for a smaller copy. The current settings and prompt are opt-in. History and generated images are excluded from the transfer.
4. Select **Review** to check the download and free space, then **Create or update**. Wait for verification to finish. To resume an interrupted copy, select the same destination.
5. Close the app and safely eject the drive. On the other PC, open **Anima Lite Portable → Anima Lite Portable.exe**, review the terms and choose a device included in your copy. Generate a test image before travelling.

![Offline copy dialog with CPU, NVIDIA GPU and CPU + GPU sizes and options](readme/offline-en.png)

**Troubleshooting** — Use **Settings → Check & repair** to verify the models and engines. Restoring missing files may require a connection. Keep the whole folder together, including `runtime`, `models` and `engines`.

**Fully portable mode** is on for new offline copies. The original ZIP uses PC storage by default. Settings, the gallery, tag index and Edge profile use `Data`. Images default to `Images`. Switching mode takes effect on restart and does not migrate older files. With it off, data uses `%LOCALAPPDATA%\AnimaLiteStandalone` and pictures default to the PC. Windows and drivers may still keep system logs or caches.

**Compatibility** — Tested on Windows 11 x64 with Microsoft Edge and .NET Framework 4.x. A clean CPU setup created about 49 MB of Edge profile data and a 36 MB tag index on the test PC. These sizes vary. The Windows ZIP includes Python 3.12.10, Pillow and the required Visual C++ runtime files. You do not need to install Python, PyTorch, ComfyUI or a CUDA toolkit. The GPU option requires a compatible NVIDIA card and driver. For 512 × 512, 4 GiB of free VRAM is a planning estimate. The app does not enforce this threshold. Use CPU if CUDA is unavailable. A managed PC may block USB executables, helper processes, local browser connections or downloads. The CPU option does not bypass those policies. Other operating systems and Windows on ARM have not been tested.

## Try a scene

Select **Examples** to preview ten scenes. Choose **Use example** to load the scene settings or **Use prompt only** to keep your own settings. Double-click a thumbnail to apply the settings directly. **Undo** restores your input.

![Example picker showing the prompt and settings for Balloons and a Robot](readme/examples-en.png)

| Magic library | Balloons and a robot | Afternoon at the florist | Snowy mountains |
| --- | --- | --- | --- |
| ![Magic library](readme/magic-library.webp) | ![Robot with balloons](readme/balloons.webp) | ![Flower shop](readme/flowers.webp) | ![Two people in snow](readme/snow.webp) |

## Controls

- **Prompt** — Type a word and press Tab to accept a tag. Open **Settings → Tag completion** to choose dictionaries.
- **LoRA** — Luc starts enabled at **0.6**. Slot 2 starts at **None**. Place compatible `.safetensors` files in `loras`, refresh the list and choose **+ Add LoRA** for a second adapter.
- **Output** — Defaults are **512 × 512**, **8 steps**, **CFG 1.0** and **WebP quality 70**. JPEG, AVIF and lossless PNG are available. You can disable embedded generation details in Settings before sharing.
- **Resolution** — Enter width and height in multiples of 16, starting at 16. The presets are shortcuts. You can enter **1024 × 1344** or another size above 1024. Available memory, the engine and the output format determine which sizes work.
- **VRAM** — v0.2.1 removes the fixed VRAM cap and the GPU utilization check that could block a job. Decoding the final image can require extra memory even after the last step. If allocation fails, reduce the dimensions, free VRAM or use CPU.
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

**Can I swap models?** This version uses a fixed set of three model files. **Add folder** finds matching copies by file hash. Renaming another checkpoint will not make it compatible. You can change the device, LoRAs and their strengths, prompt, resolution, seed, steps and CFG. The text encoder interprets the prompt locally without a separate chat model.

### For larger workflows

For more control over the model or fine details, try the [official Anima workflow](https://huggingface.co/circlestone-labs/Anima) in [ComfyUI](https://github.com/Comfy-Org/ComfyUI). To keep the same Turbo variant, use [Anima Turbo v1.2b](https://huggingface.co/circlestone-labs/Anima/blob/main/split_files/diffusion_models/anima-turbo-v1.2b.safetensors) (4.18 GB), [Qwen3 0.6B Base](https://huggingface.co/circlestone-labs/Anima/blob/main/split_files/text_encoders/qwen_3_06b_base.safetensors) (1.19 GB) and the full [Qwen-Image VAE](https://huggingface.co/circlestone-labs/Anima/blob/main/split_files/vae/qwen_image_vae.safetensors) (254 MB). The three files total about **5.62 GB**, compared with **1.94 GB** in Lite. These are file sizes, not VRAM requirements. This alternative runs separately and is never downloaded by Lite.

### Tag completion and dictionaries

Try typing `黒髪` or `black hair` in the prompt, then press **Tab** to insert a suggestion. This is text completion. It does not automatically label an uploaded image.

The release includes [asugonomi’s v2.0 Lite dictionary](https://civitai.com/models/2018479?modelVersionId=3445111), Japanese translations and supplemental terms. The CSV layout and multi-dictionary controls follow [TagComplete-Neo-Multi-CSV](https://github.com/ukr8b3g-cmyk/TagComplete-Neo-Multi-CSV). No Forge installation is required. To use your own merged lists, place `tags_merged_dedup.csv` in `app\tags\tag_files` and `merged_translations_dedup.csv` in `app\tags\translation_files`. Reopen the app. Each matching CSV takes priority over its Lite counterpart. The extra artist and character lists start off.

## Generation speed

| Test environment | First image | Next image with the model retained |
| --- | ---: | ---: |
| [RTX 5060 Ti, GPU-only offline copy](readme/magic-library.webp) | 20.00 s | 1.97 s |
| [CPU, clean Windows Sandbox with 8 GB RAM and virtual GPU off](readme/magic-library-cpu.webp) | 130.08 s | Not measured |

Select a device name to see its output. One run per timing, excluding setup and downloads. Both v0.2.0 copies ran from local storage with their own models and engines. The Sandbox had networking disabled. CPU and GPU runs used different environments. In an [earlier CPU run](readme/cpu-release.webp) with other checks in progress, the same settings took 186.25 s. The same seed can still produce small visual differences.

**Settings used** — 512 × 512, seed 24402, 8 steps, CFG 1.0, Luc 0.6, slot 2 None, WebP 70. The engine reported 1,182 of 1,184 Luc entries applied.

## Updating

Launch a newer version from another folder, close the destination copy and select that folder under **Create offline copy**. Files that pass the checks are reused. Images, history and additional engines are retained. Use a fresh destination for a smaller configuration.

## License and attribution

This independent interface is provided free of charge. “Anima” identifies the supported model. CircleStone Labs LLC and NVIDIA have not endorsed this project.

The [MIT license](LICENSE) covers the original application code and supplemental vocabulary. The bundled [Luc LoRA](licenses/Luc-LoRA.md) is a modified derivative extracted by the author from their own Anima Luc work. The model and its derivatives are generally limited to non-commercial, non-production use. Outputs may be used commercially subject to the license and third-party rights. Review the [CircleStone license](licenses/CircleStone.md), [NVIDIA terms](licenses/NVIDIA-Open-Model.txt), [NOTICE](NOTICE.txt) and [third-party notices](THIRD_PARTY_NOTICES.md) before use or redistribution.

Built on NVIDIA Cosmos

---

## 日本語

**Anima Lite Portable は、Windowsで Anima Turbo を使うための非公式UIです。** NVIDIAのGPUでもCPUでも、このPCでイラストを生成できます。作例を選び、日本語でタグを探してプロンプトを書き換え、結果を見比べられます。

**[Windows x64 版 ZIP をダウンロード](https://github.com/ukr8b3g-cmyk/Anima-Lite-Portable/releases/latest/download/Anima-Lite-Portable-Windows-x64.zip)** ・ [リリースとSHA-256](https://github.com/ukr8b3g-cmyk/Anima-Lite-Portable/releases/latest) ・ [利用条件とクレジット](THIRD_PARTY_NOTICES.md)

![日本語のメイン画面。魔法の図書館で本を読む魔法使いと青い蝶](readme/anima-lite.png)

**v0.2.2**　CPUとNVIDIA GPUで共通のZIPを1つ配布しています。Pythonも同梱しています。ネットのないPCで使う場合は、事前に[オフライン版を作成](#usbメモリで別のpcへ持ち運ぶ)してモデルとエンジンも持ち運べます。

### 最初の1枚を作る

1. ダウンロードしたZIPをすべて書き込み可能な場所へ展開し、**Anima Lite Portable.exe** を開きます。操作画面はMicrosoft Edgeで開きます。PythonやComfyUI、Strata Chatの別途インストールは不要です。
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

ダウンロードする **ZIPは1つ（66 MB）** です。展開後は **96 MB** で、アプリ本体、実行環境、Luc LoRA、タグ辞書が入っています。モデルとエンジンは別途自動取得します。下の3種類は、同じアプリの「オフライン版を作成」で選べる構成です。

| 持ち運ぶ構成 | 新規に取得するデータ | 完成したフォルダー |
| --- | ---: | ---: |
| CPU＋GPU（初期値） | 2.97 GB | **3.49 GB** |
| CPUのみ | 1.96 GB | **2.09 GB** |
| NVIDIA GPUのみ | 2.95 GB | **3.43 GB** |

モデル3点は共通なので、GPU版に約55 MB追加するとCPUでも使えます。移動先のGPUが分からないときは **CPU＋GPU** がおすすめです。準備するPCには **6 GB以上の空き** を確保し、USBメモリは更新や画像保存の余裕を見て **8 GB以上** をおすすめします。容量は十進表記の概算です。追加LoRA、プロファイル、辞書の索引、一時ファイル、生成画像の分は別に必要です。

### USBメモリで別のPCへ持ち運ぶ

ZIPだけではモデルとエンジンが不足します。ネットに接続できるPCで次の手順を済ませてください。手元に同じファイルがある場合は再利用できます。

1. 利用条件を確認して同意したら、右上の歯車から **「オフライン版を作成」** を開きます。標準の **「CPU + GPU」** なら、USBに作るフォルダーは1つです。起動後、右上の「描画デバイス」で **CPU** と **GPU（CUDA）** を切り替えられます。片方だけでよければ、作成時に「CPU」か「NVIDIA GPU」を選べます。作成元にGPUがなくてもGPU版を準備できます。
2. **「参照」** でUSBメモリか書き込み可能な親フォルダーを選びます。更新時は、移動先のアプリを閉じて既存のアプリフォルダーを選びます。
3. 設定や履歴も持ち運ぶなら **「完全ポータブルモード」** をオンのままにします。「追加したLoRAも含める」は初期値オンです。生成設定とプロンプトはチェックを入れた場合だけ引き継ぎます。作成元の履歴・生成画像はコピーしません。
4. **「内容を確認」** で追加ダウンロード量と必要な空きを確認し、**「作成開始」** を押します。検証が終わり「完了」と出るまで待ってください。中断したら同じ作成先で再開できます。
5. アプリを閉じてUSBメモリを安全に取り外します。移動先では **Anima Lite Portable** フォルダーの **Anima Lite Portable.exe** を開き、利用条件を確認します。用意したデバイスを選び、持ち出す前に1枚生成しておくと安心です。

![オフライン版の作成画面。3構成の容量、作成先、引き継ぐ項目を確認できます](readme/offline.png)

**ファイルが足りないとき**　「設定 → 環境チェック・修復」でモデルとエンジンを点検できます。取得が必要な場合はネットにつないでください。移動するときは `runtime`、`models`、`engines` を含むフォルダーごと持ち運びます。

**完全ポータブルモード** はオフライン版作成時に標準でオンです。配布ZIPを展開した直後はPC側に保存します。完全ポータブルモードでは設定・履歴・タグ索引・Edgeのプロファイルは本体横の `Data`、生成画像の初期保存先は `Images` です。設定でPCのピクチャも選べます。モード変更は次回起動時に反映し、以前のファイルは移しません。オフの場合はPCの `%LOCALAPPDATA%\AnimaLiteStandalone` を使用します。Windowsやドライバーの記録やキャッシュはPC側にも残る場合があります。

**動作条件**　Windows 11 x64、Microsoft Edge、.NET Framework 4.x のある環境で確認しています。クリーン環境のCPU試験では、PC側のEdgeデータは約49 MB、タグ索引は約36 MBでした。使用状況により変わります。Windows版ZIPにはPython 3.12.10、Pillow、必要なVisual C++ランタイムが入っています。Python、PyTorch、ComfyUI、CUDA Toolkitの別途インストールは不要です。GPU用には対応するNVIDIA製GPUとドライバーが必要です。512 × 512なら空きVRAMは4 GiBが目安です。これを下回っても生成を開始できます。CUDAが使えない場合はCPUを選んでください。USBからの実行、補助プログラム、PC内のブラウザー接続、ダウンロードが制限されている環境では、CPUを選んでも使えないことがあります。Windows on ARMと他のOSは未検証です。

### 作例から試す

「作例」を押して10枚の一覧を開きます。1枚選んで「この作例を使う」か「プロンプトだけ使う」を押します。サムネイルをダブルクリックすると設定を反映します。「元に戻す」で直前の入力に戻せます。

![作例の一覧。「風船とロボット」のプロンプトと設定を選んだ画面](readme/examples.png)

| 魔法の図書館 | 風船とロボット | 花屋の午後 | 雪山のふたり |
| --- | --- | --- | --- |
| ![本と青い蝶](readme/magic-library.webp) | ![風船を持つロボット](readme/balloons.webp) | ![花屋](readme/flowers.webp) | ![雪山](readme/snow.webp) |

### よく使う操作

- **タグ補完**　候補を選び、Tabで入力します。使う辞書は「設定」→「タグ補完」で選べます。
- **LoRA**　1本目は同梱のLucがオンで強度 **0.6**、2本目は **None** です。対応する `.safetensors` を `loras` に入れ、一覧を更新します。2本目を使うときは「＋ LoRAを追加」を押します。
- **画像形式**　初期値は **512 × 512、8ステップ、CFG 1.0、WebP品質70** です。JPEG、AVIF、可逆圧縮のPNGも選べます。共有用の画像に生成情報を埋め込みたくない場合は、生成前に設定でオフにしてください。
- **解像度**　幅と高さには16以上の16の倍数を入力します。プリセットにない **1024 × 1344** など、片辺が1024を超えるサイズも指定できます。実際に生成・保存できるサイズは空きメモリ、エンジン、保存形式によって変わります。
- **VRAM**　v0.2.1で固定のVRAM上限と、GPU使用率で生成を止める判定を撤廃しました。最終ステップの後に画像を復元する際もメモリを使います。メモリを確保できない場合は、解像度を下げるか、VRAMを空けるか、CPUを選んでください。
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

**モデルは変更できますか？** この版ではモデル3点を固定しています。「参照先を追加」は同じファイルを見つけて再利用する機能です。別のモデルを同じ名前に変えてもハッシュが一致しないため使えません。変更できるのはCPU／GPU、LoRAと強度、プロンプト、解像度、シード、ステップ、CFGなどです。TEはプロンプトの処理に使うため、会話用LLMを別に起動する必要はありません。

#### モデルやVAEを選んで本格的に制作するには

[ComfyUI](https://github.com/Comfy-Org/ComfyUI) で [Anima公式のワークフロー](https://huggingface.co/circlestone-labs/Anima) を使う方法があります。Liteと同じTurbo版を量子化前の重みで試すなら、[Anima Turbo v1.2b](https://huggingface.co/circlestone-labs/Anima/blob/main/split_files/diffusion_models/anima-turbo-v1.2b.safetensors)（4.18 GB）、[Qwen3 0.6B Base](https://huggingface.co/circlestone-labs/Anima/blob/main/split_files/text_encoders/qwen_3_06b_base.safetensors)（1.19 GB）、通常の [Qwen-Image VAE](https://huggingface.co/circlestone-labs/Anima/blob/main/split_files/vae/qwen_image_vae.safetensors)（254 MB）の組み合わせが候補です。3点で約 **5.62 GB**、Liteの3点は約 **1.94 GB** です。これはファイル容量で、必要なVRAMの値とは異なります。この構成はComfyUI用で、Liteからは取得されません。

#### タグ補完と辞書の追加

プロンプトに「黒髪」や `black hair` と入力し、候補を選んで **Tab** を押すとタグを挿入できます。入力中の言葉を補う機能です。画像の内容を解析して自動でタグを付ける機能はありません。

同梱しているのは [asugonomi氏のv2.0 Lite版辞書](https://civitai.com/models/2018479?modelVersionId=3445111)、日本語訳と補足語です。CSVの構成と複数辞書の切り替えは [TagComplete-Neo-Multi-CSV](https://github.com/ukr8b3g-cmyk/TagComplete-Neo-Multi-CSV) に合わせています。Forgeの導入は不要です。手元の統合辞書を使うときは、`tags_merged_dedup.csv` を `app\tags\tag_files` に、`merged_translations_dedup.csv` を `app\tags\translation_files` に入れ、アプリを開き直してください。追加した辞書が対応するLite版より優先されます。アーティストとキャラクターの追加辞書は初期状態ではオフです。

### 生成速度

| 測定環境 | 最初の1枚 | モデル保持中の次の1枚 |
| --- | ---: | ---: |
| [RTX 5060 Ti・GPU専用オフライン版](readme/magic-library.webp) | 20.00秒 | 1.97秒 |
| [CPU・Windows Sandbox、メモリ8 GB、仮想GPU無効](readme/magic-library-cpu.webp) | 130.08秒 | 未測定 |

環境名をクリックすると実際の出力を開けます。初回セットアップとダウンロードを除き、各欄1回ずつの実測です。いずれもv0.2.0のオフライン版をローカルディスクに置き、同じフォルダー内のモデルとエンジンを使いました。Sandboxはネット接続も無効です。CPUとGPUでは実行環境が異なります。[ほかの検査を並行していた以前のCPU試験](readme/cpu-release.webp) では同じ設定で186.25秒でした。シードを揃えても細部が変わることがあります。

**測定条件**　512 × 512、シード24402、8ステップ、CFG 1.0、Luc 0.6、2本目なし、WebP品質70。エンジンの記録ではLucの1,184項目中1,182項目が適用されました。

### 更新方法

更新元を別の場所で起動し、移動先のアプリを閉じて「オフライン版を作成」から既存フォルダーを選びます。内容が一致するファイルは再利用します。既存画像・履歴や別構成のエンジンは削除しません。容量を小さくする場合は新しい作成先を選びます。

### ライセンスとクレジット

Anima Lite Portable は個人が無償で公開する独立した操作画面です。Anima の名称は対応モデルを示すために使用しています。CircleStone Labs LLC や NVIDIA の公式製品・公認製品ではありません。

アプリ独自のコードと補足語には [MITライセンス](LICENSE) が適用されます。[同梱のLuc LoRA](licenses/Luc-LoRA.md) は作者が自作のAnima Lucなどから差分を抽出した派生物です。モデルと派生物は原則として非商用・非本番用途に限られます。生成画像は、規約と第三者の権利を守ったうえで商用にも利用できます。利用・再配布の前に [CircleStoneの条件](licenses/CircleStone.md)、[NVIDIAの条件](licenses/NVIDIA-Open-Model.txt)、[NOTICE](NOTICE.txt)、[その他の利用条件](THIRD_PARTY_NOTICES.md) を確認してください。

Built on NVIDIA Cosmos
