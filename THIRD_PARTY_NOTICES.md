# Anima Lite | 使用素材とライセンス / Third-party notices

本アプリは独立したプロジェクトです。モデル名は互換性と由来を説明するために記載しています。各ライセンスの原文が優先します。

This is an independent application. The MIT license in [LICENSE](LICENSE) covers the original application code and the original supplemental vocabulary. Third-party components, model weights, adapters, examples and their respective rights remain separate. See [NOTICE](NOTICE.txt) for the attribution and modification notices.

## 同梱 / Included

- [Strata Chat Remote](https://github.com/ukr8b3g-cmyk/Strata-Chat-Remote) · adapted generation and interface code. [MIT](licenses/Strata-Chat-Remote.txt).
- [Luc LoRA](licenses/Luc-LoRA.md) · modified by ukr8b3g-cmyk. Diff extracted from the author's own Anima Luc. [CircleStone](licenses/CircleStone.md) and [NVIDIA](licenses/NVIDIA-Open-Model.txt). Keep the model notices with this adapter.
- [Danbooru tag complete csv, v2.0 Lite by asugonomi](https://civitai.com/models/2018479?modelVersionId=3445111) · the publisher permits use, modification and redistribution. Original split tag CSV and Japanese translation CSV, unchanged. [Original instructions](licenses/dictionary-readme.txt). The two common vocabulary CSVs are separate additions. The previous TagComplete-Neo merged dictionary, extended artist dictionary and character expansions are optional user imports.
- 10 local AI-generated examples plus documentation illustrations. These demonstrate controls and do not grant rights to third-party characters, marks or styles.
- [CPython 3.12.10 embeddable x64](https://www.python.org/downloads/release/python-31210/) · search path adjusted in python312._pth. See runtime/LICENSE.txt in the Windows ZIP, including third-party software notices.
- [Pillow 13.0.0](https://pypi.org/project/pillow/13.0.0/) · see runtime/pillow-13.0.0.dist-info/licenses/LICENSE in the ZIP for Pillow and its bundled libraries. FreeType Project and Independent JPEG Group acknowledgments in [NOTICE](NOTICE.txt).
- [Microsoft Visual C++ 2022 CRT and OpenMP](https://learn.microsoft.com/en-us/visualstudio/releases/2022/redistribution) · unmodified x64 app-local redistributables under the terms of the applicable Visual Studio license. Edge and Windows are supplied by the operating environment.

## 初回に確認または取得 / Reused or downloaded

The ZIP excludes the large model, text encoder, decoder, drawing engine and CUDA libraries. File identities, download URLs and hashes are in components.json in the source or the ZIP's app folder. Engine dependency notices remain alongside the installed binaries.

| ファイル / Component | 参照元 / Source | 利用条件 / Terms |
| --- | --- | --- |
| Anima Turbo v1.2b Q4_K_M | [EternalDragon](https://huggingface.co/EternalDragon/Anima-Turbo-V1.2b-GGUF/tree/c292972999aa9017a626f6429193917079bd31af) · [Anima](https://huggingface.co/circlestone-labs/Anima) | [CircleStone v1.2](licenses/CircleStone.md) · [NVIDIA Open Model](licenses/NVIDIA-Open-Model.txt) |
| Qwen3 0.6B Base Q2_K | [mradermacher](https://huggingface.co/mradermacher/Qwen3-0.6B-Base-GGUF/tree/b8b11a6dbbb14c739e25018f3f77abac860c28f4) · [Qwen](https://huggingface.co/Qwen/Qwen3-0.6B-Base) | [Apache 2.0](licenses/Apache-2.0.txt) |
| taew2_1 | [madebyollin / TAEHV](https://github.com/madebyollin/taehv/tree/9055eee0391548d1787938d040a161cbe396bf98) | [MIT](licenses/TAEHV.txt) |
| stable-diffusion.cpp | [leejet / f5917dd](https://github.com/leejet/stable-diffusion.cpp/releases/tag/master-1278-f5917dd) | [MIT](licenses/stable-diffusion.cpp.txt) · see accompanying ggml, libwebp, libwebm, BoringSSL and CUTLASS notices where applicable |
| CUDA 12 runtime and cuBLAS | GPU engine download only | [NVIDIA CUDA license](https://docs.nvidia.com/cuda/archive/12.8.0/eula/index.html) |

The Microsoft runtime components in the release are provided for use with this application. The application’s MIT license does not grant separate redistribution rights to those components.

Built on NVIDIA Cosmos

Licensed by NVIDIA Corporation under the NVIDIA Open Model License

[CircleStone original](https://huggingface.co/circlestone-labs/Anima/blob/1bb9a04f43992ebb2ad28bcdb79bf14fc6ddf101/LICENSE.md) · [NVIDIA original](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/)
