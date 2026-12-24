# Building the Windows x64 release

Use Windows x64, Python 3.12 or later, the 64-bit .NET Framework C# compiler and licensed Visual Studio 2022 x64 VC143 CRT and OpenMP redistributables. To override discovery, set `ANIMA_REDIST` to the x64 directory containing both `Microsoft.VC143.CRT` and `Microsoft.VC143.OpenMP`. Review [Microsoft's redistribution list](https://learn.microsoft.com/en-us/visualstudio/releases/2022/redistribution) and the license for the installed product.

From the project root, run the following commands in PowerShell.

```powershell
python -B tools\build.py
& '.\dist\Anima Lite Portable\runtime\python.exe' -I -B -X utf8 tools\check_package.py
```

The build downloads the pinned Python embedded distribution and Pillow wheel from python.org and PyPI. It verifies SHA-256 before use. To reuse cached files, set `ANIMA_BUILD_CACHE` to the cache directory. The default is `.build-cache`.

The package is written to `dist\Anima-Lite-Portable-Windows-x64.zip`, alongside a SHA-256 file and the unpacked application. Use a clean checkout for a release. The verifier checks the ZIP, installed file contents, licenses, bundled assets and documentation. Building does not install the inference engine or models.

## 日本語

Windows x64、Python 3.12以上、.NET Framework の64ビットC#コンパイラ、正規ライセンスのVisual Studio 2022のx64用VC143 CRT・OpenMP再頒布ファイルを使います。自動検出できない場合は、両方のフォルダーがあるx64ディレクトリを `ANIMA_REDIST` に指定してください。再配布する場合は、使用する製品の契約とMicrosoftの再頒布対象一覧を確認してください。

リポジトリ直下で上の2行を実行します。Python埋め込み版とPillowは初回に取得し、SHA-256で照合します。成果物は `dist` フォルダーのWindows版ZIP、ハッシュファイル、展開済みアプリです。2行目でZIPと展開内容、同梱素材、利用条件、READMEの画像と相対リンクを検査します。描画エンジンとモデルの取得はアプリ起動後です。
