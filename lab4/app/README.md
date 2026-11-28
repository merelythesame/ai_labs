# Telegram-бот для локальної транскрибації та сумаризації голосових повідомлень

Асинхронний Telegram-бот на базі `aiogram 3`, який приймає голосові повідомлення та відеокружечки, конвертує їх у формат `WAV 16 kHz mono` за допомогою `ffmpeg`, розпізнає мовлення через `whisper.cpp` та формує стислий виклад тексту за допомогою Qwen3-4B.

Обидві моделі працюють локально. Взаємодія з моделями здійснюється через HTTP API з використанням OpenAI Python SDK.

## Використані моделі

| Призначення | Модель | Квантизація | Рантайм |
|---|---|---|---|
| Розпізнавання мовлення | Whisper Large V3 Turbo | Q5_0 | whisper.cpp |
| Сумаризація тексту | Qwen3-4B | Q4_K_M | llama.cpp |

## Структура проєкту

```text
tg-whisper-bot/
├── .env               # Змінні середовища та секрети
├── .env.example       # Шаблон конфігурації
├── requirements.txt   # Python-залежності
├── whisper_client.py  # Конвертація аудіо та транскрибація
├── llm_client.py      # Сумаризація тексту
├── bot.py             # Обробка повідомлень Telegram
└── README.md          # Інструкція зі встановлення та запуску
```

## 1. Встановлення системних залежностей

### Linux (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install -y git ffmpeg build-essential cmake \
    libvulkan-dev glslang-tools spirv-headers vulkan-tools \
    python3 python3-venv python3-pip curl
```

Перевірка підтримки Vulkan:

```bash
vulkaninfo --summary
```

### macOS (Apple Silicon)

```bash
brew install git ffmpeg cmake python
```

На пристроях з Apple Silicon підтримка Metal GPU вмикається автоматично під час збірки.

### Windows (PowerShell)

```powershell
winget install -e --id Git.Git
winget install -e --id Kitware.CMake
winget install -e --id Gyan.FFmpeg
winget install -e --id Python.Python.3.12
```

Для збірки також необхідно встановити Visual Studio Build Tools з підтримкою C++.

## 2. Встановлення whisper.cpp

### Linux (Vulkan)

```bash
git clone https://github.com/ggml-org/whisper.cpp.git ~/whisper.cpp
cd ~/whisper.cpp

cmake -B build -DGGML_VULKAN=ON -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release -j
```

### macOS (Metal)

```bash
git clone https://github.com/ggml-org/whisper.cpp.git ~/whisper.cpp
cd ~/whisper.cpp

cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release -j
```

### Windows (CPU)

```powershell
git clone https://github.com/ggml-org/whisper.cpp.git $HOME\whisper.cpp
cd $HOME\whisper.cpp

cmake -B build
cmake --build build --config Release
```

### Завантаження моделі Whisper

Linux та macOS:

```bash
cd ~/whisper.cpp
bash models/download-ggml-model.sh large-v3-turbo-q5_0
```

Windows:

```powershell
cd $HOME\whisper.cpp
.\models\download-ggml-model.cmd large-v3-turbo-q5_0
```

## 3. Встановлення llama.cpp

### Linux (Vulkan)

```bash
git clone https://github.com/ggml-org/llama.cpp.git ~/llama.cpp
cd ~/llama.cpp

cmake -B build-vulkan -DGGML_VULKAN=ON -DCMAKE_BUILD_TYPE=Release
cmake --build build-vulkan --config Release -j
```

### macOS (Metal)

```bash
git clone https://github.com/ggml-org/llama.cpp.git ~/llama.cpp
cd ~/llama.cpp

cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release -j
```

### Windows (CPU)

```powershell
git clone https://github.com/ggml-org/llama.cpp.git $HOME\llama.cpp
cd $HOME\llama.cpp

cmake -B build
cmake --build build --config Release
```

### Завантаження моделі Qwen3-4B

Офіційний репозиторій моделі:

https://huggingface.co/Qwen/Qwen3-4B-GGUF

Linux та macOS:

```bash
mkdir -p ~/llama.cpp/models

curl -fL \
    https://huggingface.co/Qwen/Qwen3-4B-GGUF/resolve/main/Qwen3-4B-Q4_K_M.gguf \
    -o ~/llama.cpp/models/Qwen3-4B-Q4_K_M.gguf
```

Windows:

```powershell
New-Item -ItemType Directory -Force "$HOME\llama.cpp\models"

curl.exe -fL `
    "https://huggingface.co/Qwen/Qwen3-4B-GGUF/resolve/main/Qwen3-4B-Q4_K_M.gguf" `
    -o "$HOME\llama.cpp\models\Qwen3-4B-Q4_K_M.gguf"
```

## 4. Запуск локальних серверів

Сервери необхідно запускати в окремих терміналах.

### Linux

Запуск whisper-server:

```bash
~/whisper.cpp/build/bin/whisper-server \
    -m ~/whisper.cpp/models/ggml-large-v3-turbo-q5_0.bin \
    -l uk \
    --host 127.0.0.1 \
    --port 8081
```

Запуск llama-server:

```bash
~/llama.cpp/build-vulkan/bin/llama-server \
    -m ~/llama.cpp/models/Qwen3-4B-Q4_K_M.gguf \
    --alias local \
    --host 127.0.0.1 \
    --port 8080 \
    --ctx-size 4096 \
    --parallel 4 \
    --jinja \
    --reasoning off \
    --n-gpu-layers 99
```

### macOS

Запуск whisper-server:

```bash
~/whisper.cpp/build/bin/whisper-server \
    -m ~/whisper.cpp/models/ggml-large-v3-turbo-q5_0.bin \
    -l uk \
    --host 127.0.0.1 \
    --port 8081
```

Запуск llama-server:

```bash
~/llama.cpp/build/bin/llama-server \
    -m ~/llama.cpp/models/Qwen3-4B-Q4_K_M.gguf \
    --alias local \
    --host 127.0.0.1 \
    --port 8080 \
    --ctx-size 4096 \
    --parallel 4 \
    --jinja \
    --reasoning off \
    --n-gpu-layers 99
```

### Windows (PowerShell)

Запуск whisper-server:

```powershell
& "$HOME\whisper.cpp\build\bin\Release\whisper-server.exe" `
    -m "$HOME\whisper.cpp\models\ggml-large-v3-turbo-q5_0.bin" `
    -l uk `
    --host 127.0.0.1 `
    --port 8081
```

Запуск llama-server:

```powershell
& "$HOME\llama.cpp\build\bin\Release\llama-server.exe" `
    -m "$HOME\llama.cpp\models\Qwen3-4B-Q4_K_M.gguf" `
    --alias local `
    --host 127.0.0.1 `
    --port 8080 `
    --ctx-size 4096 `
    --parallel 4 `
    --jinja `
    --reasoning off `
    --n-gpu-layers 0
```

Шляхи до виконуваних файлів у Windows можуть відрізнятися залежно від конфігурації збірки.

### Параметри запуску llama-server

| Параметр | Призначення |
|---|---|
| `--alias local` | Ідентифікатор моделі в API |
| `--host 127.0.0.1` | Доступ до сервера лише через локальний інтерфейс |
| `--port 8080` | Порт сервера |
| `--ctx-size 4096` | Загальний розмір контексту сервера |
| `--parallel 4` | Кількість паралельних слотів |
| `--jinja` | Використання шаблону діалогу моделі |
| `--reasoning off` | Вимкнення режиму міркування |
| `--n-gpu-layers 99` | Перенесення всіх можливих шарів моделі на GPU |
| `--n-gpu-layers 0` | Виконання моделі на CPU |

За цієї конфігурації загальний контекст 4096 токенів розподіляється між чотирма паралельними слотами. Для забезпечення контексту 4096 токенів на кожен слот необхідно встановити `--ctx-size 16384`, що збільшить споживання пам'яті.

### Адреси локальних серверів

| Сервер | Адреса |
|---|---|
| Whisper | `http://127.0.0.1:8081` |
| Qwen3-4B | `http://127.0.0.1:8080/v1` |

### Перевірка роботи llama-server

```bash
curl http://127.0.0.1:8080/health
```

Перевірка доступності моделі:

```bash
curl http://127.0.0.1:8080/v1/models
```

Для перевірки використання GPU перегляньте журнал запуску сервера. У ньому має бути інформація про виявлений GPU та перенесення шарів моделі на нього.

## 5. Налаштування Telegram-бота

Перейдіть до директорії проєкту та створіть віртуальне середовище.

### Linux та macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
```

### Windows

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

Copy-Item .env.example .env
```

Вкажіть у файлі `.env` токен Telegram-бота, отриманий через `@BotFather`, та перевірте відповідність адрес локальних серверів.

Не додавайте файл `.env` до Git.

## 6. Запуск Telegram-бота

Переконайтеся, що `whisper-server` та `llama-server` запущені.

```bash
python bot.py
```

## 7. Принцип роботи

1. Користувач надсилає голосове повідомлення або відеокружечок.
2. Бот завантажує медіафайл.
3. FFmpeg конвертує аудіо у формат WAV 16 kHz mono.
4. Whisper виконує розпізнавання мовлення.
5. Qwen3-4B формує стислий виклад отриманого тексту.
6. Бот надсилає результат користувачу.

## 8. Особливості застосунку

- Локальний інференс моделей без використання хмарних AI API.
- Підтримка української мови.
- Асинхронна обробка повідомлень.
- Апаратне прискорення через Vulkan або Metal.
- Підтримка виконання моделей на CPU.
- Використання квантизованих моделей для зменшення споживання пам'яті.
- Відсутність витрат на платні API транскрибації та сумаризації.

## Використані технології

- Python
- aiogram 3
- OpenAI Python SDK
- FFmpeg
- whisper.cpp
- llama.cpp
- Whisper Large V3 Turbo
- Qwen3-4B