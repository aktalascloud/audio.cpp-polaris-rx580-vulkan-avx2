# audio.cpp · Radeon RX 580 · Polaris Vulkan

**Local speech and audio / Локальная речь и звук** · Windows x64 · GCN 4 / gfx803 · AVX2

[Download / Скачать](https://github.com/aktalascloud/audio.cpp-polaris-rx580-vulkan-avx2/releases/latest) · [Русский](#русский) · [Build / Сборка](#build) · [Upstream README](README.upstream.md)

## Measurements / Замеры

2026-12-22 · [v0.9.9-80bc63e0-polaris.1](https://github.com/aktalascloud/audio.cpp-polaris-rx580-vulkan-avx2/releases/tag/v0.9.9-80bc63e0-polaris.1) · Windows build 26200 · AMD Radeon RX 580 2048SP (Vulkan Wave64, driver 31.0.14037.18001) · Xeon E5-2696 v3 (10C/20T visible) · 32 GB RAM · 12 CPU threads.

PocketTTS English Q8_0 · Alba · seed 42 · “The red ceramic cup is on the table.” · 24 kHz PCM16 · 53,760 frames (2.24 s) per response.

| Backend | Ready / Готовность | First / Первый | Warm 1 | Warm 2 | Warm mean / Среднее |
|---|---:|---:|---:|---:|---:|
| CPU | 0.538 s | 1.321 s | 1.310 s | 1.346 s | 1.328 s |
| Vulkan | 0.533 s | 2.393 s | 0.350 s | 0.353 s | 0.3515 s |

**3.78×** lower elapsed time ratio (CPU / Vulkan) on two warm requests. CPU won the first request. Server readiness is measured separately by polling, excluding model hashing. All six WAVs were non-silent. Waveform hashes differ between backends. No listening test or comparison to a stock binary.

После прогрева отношение времени CPU к времени Vulkan составило **3,78**. Первый запрос быстрее на CPU. Готовность сервера измерена отдельно, без подсчёта хешей. Все шесть WAV содержат сигнал. Хеши CPU и Vulkan различаются. Качество голоса и выигрыш относительно оригинальной сборки не оценивались.

[Model / Модель](https://huggingface.co/audio-cpp/audio.cpp-gguf/tree/main/PocketTTS-GGUF/english) — keep `embeddings/alba.safetensors` next to the model directory as packaged. Сохраните структуру каталога с подпапкой embeddings.

**Evidence / Данные** · [cpu.json](benchmarks/cpu.json) · [vulkan.json](benchmarks/vulkan.json) · [Python script / Скрипт](benchmarks/benchmark.py)

Python 3.11+ · run from a writable directory with the release binary and models. Запускайте из папки с правами записи. Скрипт поднимает временный сервер на localhost, записывает результаты и завершает только свой процесс.

```powershell
python -m pip install numpy
python .\benchmarks\benchmark.py .\audiocpp_server.exe .\english\pocket-tts-english-q8_0.gguf cpu
Rename-Item results.json cpu.json
python .\benchmarks\benchmark.py .\audiocpp_server.exe .\english\pocket-tts-english-q8_0.gguf vulkan
Rename-Item results.json vulkan.json
```



## English

Vulkan queue 0 on Polaris, Flash Attention changes and staged mapping of GGUF tensors on Windows. Use `gguf_mapping=full` for full mapping. Full model-set build. Voice models need compatible weights and sometimes a vocoder. See the [server guide](app/server/README.md).

**Hardware.** Target system — Radeon RX 580 2048SP 8 GB, Xeon E5-2696 v3 (Haswell), 32 GB RAM. RX 470, 480, 570 and 590 are candidates, untested here. Requires a Vulkan driver, AVX2, FMA and F16C. No CUDA or ROCm required.

**Quick start.** Download `audio.cpp-polaris-rx580-vulkan-avx2-win-x64.zip` and the SHA-256 file from Releases. Compare the checksum, unzip into a separate folder and keep the DLLs beside the EXE. Bring your own model. Run the PowerShell example below from the extracted directory with your model paths. Keep the server on localhost. If memory runs out, unload other GPU models and reduce the workload.

## Русский

Очередь Vulkan 0 на Polaris, изменения Flash Attention и поэтапное отображение тензоров GGUF в память Windows. Полное отображение можно выбрать через `gguf_mapping=full`. Включена полная конфигурация сервера. Нужны совместимые веса голоса, иногда отдельный вокодер. [Руководство по API](app/server/README.md).

**Железо.** Целевая система — Radeon RX 580 2048SP 8 ГБ, Xeon E5-2696 v3 (Haswell), 32 ГБ ОЗУ. Другие карты Polaris, включая RX 470, 480, 570 и 590, могут подойти, но на них сборка не проверялась. Нужны драйвер Vulkan и процессор с AVX2, FMA и F16C. CUDA и ROCm не требуются.

**Быстрый старт.** Скачайте ZIP для Windows и файл SHA-256 из Releases. Сверьте сумму, распакуйте в отдельную папку и оставьте DLL рядом с EXE. Модели скачиваются отдельно. Выполните пример в PowerShell из папки сборки, подставив свои пути. Оставьте сервер на localhost. При нехватке памяти выгрузите другие модели с видеокарты и уменьшите нагрузку.

### PowerShell

```powershell
Get-FileHash ./audio.cpp-polaris-rx580-vulkan-avx2-win-x64.zip -Algorithm SHA256
```

```powershell
.\audiocpp_server.exe --help
.\audiocpp_server.exe --host 127.0.0.1 --backend vulkan --task tts --family pocket_tts --model .\pocket-tts-english-bf16.gguf --voice-ref .\sample.wav
```

## Build

Windows x64 · MinGW-w64 GCC · CMake · Ninja · Vulkan SDK (glslc) · SPIR-V Headers. Release, -O3, Haswell tuning, LTO off.

```powershell
git clone --recurse-submodules https://github.com/aktalascloud/audio.cpp-polaris-rx580-vulkan-avx2.git
cd audio.cpp-polaris-rx580-vulkan-avx2
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release "-DCMAKE_C_FLAGS_RELEASE=-O3 -DNDEBUG -mtune=haswell -mstackrealign -fno-lto" "-DCMAKE_CXX_FLAGS_RELEASE=-O3 -DNDEBUG -mtune=haswell -mstackrealign -fno-lto" -DGGML_NATIVE=OFF -DGGML_AVX2=ON -DGGML_FMA=ON -DGGML_F16C=ON -DAUDIOCPP_MODEL_SET=full -DAUDIOCPP_DEPLOYMENT_BUILD=ON -DAUDIOCPP_BUILD_NATIVE_MODEL_MANAGER=OFF -DENGINE_ENABLE_VULKAN=ON -DENGINE_ENABLE_NATIVE_CPU=OFF -DBUILD_SHARED_LIBS=OFF
cmake --build build --target audiocpp_server -j 4
```

[Source snapshot / Базовая версия](https://github.com/0xShug0/audio.cpp/tree/80bc63e0f731d1b865a151dcc12c57ab01688368) · [Patches / Патчи](patches) · [License / Лицензия](LICENSE).
Patches are already applied. Патчи уже включены в исходники. Сторонние компоненты сохраняют свои лицензии.
