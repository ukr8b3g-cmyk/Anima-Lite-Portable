[日本語の説明へ](#日本語)

# Anima Lite

**An unofficial Windows x64 interface for Anima Turbo.** Generate illustrations on your own PC with an NVIDIA GPU or a CPU. Start with a built-in scene, edit its prompt with English or Japanese tag suggestions, and compare the results without leaving the window.

**[Download the Windows x64 ZIP](https://github.com/ukr8b3g-cmyk/Anima-Lite/releases/latest/download/Anima-Lite-Windows-x64.zip)** · [Release notes and SHA-256](https://github.com/ukr8b3g-cmyk/Anima-Lite/releases/latest) · [Licenses](THIRD_PARTY_NOTICES.md)

![English interface with a witch reading a book and a glowing blue butterfly](readme/anima-lite-en.png)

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

## Try a scene

Choose one of the ten **Examples** and select **Use settings**. Change one detail, such as the color of the butterfly, and keep the same seed to compare the result. The first image below was generated with Luc at 0.6. The other three illustrate more scenes in the gallery.

| Magic library | Balloons and a robot | Afternoon at the florist | Snowy mountains |
| --- | --- | --- | --- |
| ![Magic library](readme/magic-library.webp) | ![Robot with balloons](readme/balloons.webp) | ![Flower shop](readme/flowers.webp) | ![Two people in snow](readme/snow.webp) |

## Controls

- **Prompt** — Type a tag or a Japanese search word, select a suggestion and press Tab. The Lite tag list, Japanese translations and supplemental terms are enabled initially. Extra artist and character dictionaries are optional. See [CSV locations](NOTICE.txt) and **Settings → Tag completion**.
- **LoRA** — Luc starts enabled at **0.6**. Slot 2 starts at **None**. Place compatible `.safetensors` files in `loras`, refresh the list and choose **+ Add LoRA** for a second adapter.
- **Output** — Defaults are **512 × 512**, **8 steps**, **CFG 1.0** and **WebP quality 70**. JPEG, AVIF and lossless PNG are available. You can disable embedded generation details in Settings before sharing.
- **GPU memory** — By default the engine can keep the GPU model for **60 seconds** after generation. Keep the same adapters and strengths for faster repeat runs. Turn retention off in **Advanced** to release VRAM sooner.

<details>
<summary>See Japanese tag search in the English interface</summary>

![Japanese tag lookup and selectable suggestions in the English UI](readme/tag-completion-en.png)

</details>

## Setup size and measured speed

Windows 11 x64 with Microsoft Edge was tested. Allow **6 GB of free disk space** for setup. For the NVIDIA option, start with at least **4 GiB of free VRAM** at 512 × 512. Actual requirements depend on resolution, adapters and other applications.

| Device | Additional download on a clean PC | First image | Next image with model retained |
| --- | ---: | ---: | ---: |
| [NVIDIA RTX 5060 Ti](readme/magic-library.webp) | 2.95 GB | 19.56 s | 2.11 s |
| [CPU in Windows Sandbox, release check](readme/cpu-release.webp) | 1.96 GB | 186.25 s | Not measured |

Click a device name to inspect its output. One run per timing on the same scene, excluding downloads. The CPU guest had 8 GB of RAM and virtual GPU disabled. Other checks ran on the host during this CPU test. [An earlier run with the same prompt and settings](readme/magic-library-cpu.webp) took 107.72 s. The GPU test ran on the host. These are examples from separate environments. Identical seeds and settings can still produce small visual differences between runs.

**Settings used** — Anima Turbo v1.2b Q4_K_M, Qwen3 0.6B Base Q2_K, TAEHV, 512 × 512, seed 24402, 8 steps, CFG 1.0, Luc 0.6, slot 2 None, WebP 70. The engine reported 1,182 of 1,184 Luc entries applied.

## Files and updates

- The Windows ZIP includes the launcher, runtime, Luc adapter, tag dictionaries and ten examples. The source archives on GitHub are for building the application.
- The image model, text encoder, decoder and selected engine are fetched during setup. Switching devices reuses the three model files. [Component sources and terms](THIRD_PARTY_NOTICES.md)
- Images default to `%USERPROFILE%\Pictures\Anima Lite`. Settings, history, managed downloads and the dictionary index are in `%LOCALAPPDATA%\AnimaLiteStandalone`. Extract updates into a fresh folder. Carry over any LoRAs or CSVs you added yourself.

## License and attribution

This independent interface is provided free of charge. “Anima” identifies the supported model. CircleStone Labs LLC and NVIDIA have not endorsed this project.

The [MIT license](LICENSE) covers the original application code and supplemental vocabulary. The bundled [Luc LoRA](licenses/Luc-LoRA.md) is a modified derivative extracted by the author from their own Anima Luc work. The model and its derivatives are generally limited to non-commercial, non-production use. Outputs may be used commercially subject to the license and third-party rights. Review the [CircleStone license](licenses/CircleStone.md), [NVIDIA terms](licenses/NVIDIA-Open-Model.txt), [NOTICE](NOTICE.txt) and [third-party notices](THIRD_PARTY_NOTICES.md) before use or redistribution.

Built on NVIDIA Cosmos

---

## 日本語

**Anima Lite は、Windowsで Anima Turbo を使うための非公式UIです。** NVIDIAのGPUでもCPUでも、このPCでイラストを生成できます。作例を選び、日本語でタグを探してプロンプトを書き換え、結果を見比べられます。

**[Windows x64 版 ZIP をダウンロード](https://github.com/ukr8b3g-cmyk/Anima-Lite/releases/latest/download/Anima-Lite-Windows-x64.zip)** ・ [リリースとSHA-256](https://github.com/ukr8b3g-cmyk/Anima-Lite/releases/latest) ・ [利用条件とクレジット](THIRD_PARTY_NOTICES.md)

![日本語のメイン画面。魔法の図書館で本を読む魔法使いと青い蝶](readme/anima-lite.png)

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

### 作例から試す

「作例」の10枚から1枚を選んで **「この設定を使う」** を押します。例えばシードを固定し、蝶の色だけを変えると違いを見比べられます。左端はLucを強度0.6で適用して実際に生成した画像です。

| 魔法の図書館 | 風船とロボット | 花屋の午後 | 雪山のふたり |
| --- | --- | --- | --- |
| ![本と青い蝶](readme/magic-library.webp) | ![風船を持つロボット](readme/balloons.webp) | ![花屋](readme/flowers.webp) | ![雪山](readme/snow.webp) |

### よく使う操作

- **タグ補完**　日本語や英語を入力し、候補を選んでTabキーで確定します。初期状態はLite版のタグと日本語訳、補足語が有効です。アーティスト・キャラクター用の追加辞書は任意です。[CSVの配置先](NOTICE.txt)を確認し、「設定」→「タグ補完」で有効にします。
- **LoRA**　1本目は同梱のLucがオンで強度 **0.6**、2本目は **None** です。対応する `.safetensors` を `loras` に入れ、一覧を更新します。2本目を使うときは「＋ LoRAを追加」を押します。
- **画像形式**　初期値は **512 × 512、8ステップ、CFG 1.0、WebP品質70** です。JPEG、AVIF、可逆圧縮のPNGも選べます。共有用の画像に生成情報を埋め込みたくない場合は、生成前に設定でオフにしてください。
- **GPUメモリ**　初期設定では生成後に最大 **60秒** モデルを保持し、同じLoRAと強度での連続生成を速くします。早めにVRAMを空けたい場合は「詳細設定」で保持をオフにできます。

<details>
<summary>日本語でタグを検索した画面を見る</summary>

![日本語のキーワードと英語タグの補完候補](readme/tag-completion.png)

</details>

### 動作環境と生成時間

Windows 11 x64 と Microsoft Edge で動作を確認しました。初回は一時ファイルを含め、ディスクに **6 GB以上の空き** を見込んでください。NVIDIAのGPUで512 × 512を生成する場合は、空きVRAM **4 GiB以上** が目安です。必要量は解像度やLoRA、ほかのソフトの利用状況によって変わります。

| 測定環境 | 新規導入時の追加取得 | 最初の1枚 | モデル保持中の次の1枚 |
| --- | ---: | ---: | ---: |
| [NVIDIA RTX 5060 Ti](readme/magic-library.webp) | 約2.95 GB | 19.56秒 | 2.11秒 |
| [Windows SandboxのCPU・公開前確認](readme/cpu-release.webp) | 約1.96 GB | 186.25秒 | 未測定 |

環境名をクリックすると、それぞれの生成画像が開きます。同じ題材で各欄1回ずつ計測し、ダウンロード時間は除いています。CPU側はメモリ8 GB、仮想GPU無効のSandboxで、GPU側は実機での参考値です。今回のCPU計測中は実機でほかの検査も並行していました。[同じプロンプトと設定での前回のCPU出力](readme/magic-library-cpu.webp)は107.72秒でした。シードと設定を揃えても、実行ごとに細部が変わる場合があります。

**測定条件**　Anima Turbo v1.2b Q4_K_M、Qwen3 0.6B Base Q2_K、TAEHV、512 × 512、シード24402、8ステップ、CFG 1.0、Luc 0.6、2本目なし、WebP品質70。エンジンのログではLucの1,184項目中1,182項目が適用されました。

### 保存場所と更新

- Windows版ZIPには起動ファイル、実行環境、Luc LoRA、タグ辞書、作例10枚が入っています。GitHubの「Source code」は開発者向けです。
- 画像モデル、テキストエンコーダー、デコーダー、使用するエンジンは初回の準備で取得します。CPUとGPUでモデル3点を共用します。[取得元と利用条件](THIRD_PARTY_NOTICES.md)
- 画像の初期保存先は `%USERPROFILE%\Pictures\Anima Lite` です。設定、履歴、アプリが取得したファイル、辞書の索引は `%LOCALAPPDATA%\AnimaLiteStandalone` にあります。更新版は新しいフォルダーに展開し、自分で追加したLoRAや辞書は引き継いでください。

### ライセンスとクレジット

Anima Lite は個人が無償で公開する独立した操作画面です。Anima の名称は対応モデルを示すために使用しています。CircleStone Labs LLC や NVIDIA の公式製品・公認製品ではありません。

アプリ独自のコードと補足語には [MITライセンス](LICENSE) が適用されます。[同梱のLuc LoRA](licenses/Luc-LoRA.md) は作者が自作のAnima Lucなどから差分を抽出した派生物です。モデルと派生物は原則として非商用・非本番用途に限られます。生成画像は、規約と第三者の権利を守ったうえで商用にも利用できます。利用・再配布の前に [CircleStoneの条件](licenses/CircleStone.md)、[NVIDIAの条件](licenses/NVIDIA-Open-Model.txt)、[NOTICE](NOTICE.txt)、[その他の利用条件](THIRD_PARTY_NOTICES.md) を確認してください。

Built on NVIDIA Cosmos
