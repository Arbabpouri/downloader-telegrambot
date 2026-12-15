# Downloader Telegram Bot

[![Python](https://img.shields.io/badge/Python-3.13%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Telethon](https://img.shields.io/badge/Telethon-1.40-26A5E4?logo=telegram&logoColor=white)](https://docs.telethon.dev/)
[![aiogram](https://img.shields.io/badge/aiogram-3.22-26A5E4?logo=telegram&logoColor=white)](https://docs.aiogram.dev/)
[![Redis Queue](https://img.shields.io/badge/RQ-Redis%20Queue-DC382D?logo=redis&logoColor=white)](https://python-rq.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-SQLAlchemy%202.0-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)

An asynchronous, multilingual Telegram media downloader bot powered by **Telethon**, **aiogram**, **RQ (Redis Queue)**, **PostgreSQL**, and **yt-dlp**. Users can send supported social media links in private chats or groups to download videos, photos, and audio tracks with background worker processing and database-backed caching.

---

## Features

- **Multi-Platform Media Downloads**
  - **YouTube** (`youtube.com`, `youtu.be`) — Fetches video metadata, thumbnail, and available MP4 resolutions for interactive inline quality selection via `yt-dlp`; supports database-stored `cookies.txt` updates via `/addcookie` with automatic expiry alerts to admins.
  - **Instagram** (`instagram.com`) — Downloads posts, reels, and stories.
  - **TikTok** (`tiktok.com`, `vm.tiktok.com`, `vt.tiktok.com`) — Downloads watermark-free videos.
  - **SoundCloud** (`soundcloud.com`, `m.soundcloud.com`, `on.soundcloud.com`) — Extracts MP3 audio with embedded cover thumbnails via `yt-dlp` and FFmpeg.
  - **Pinterest** (`pinterest.*`, `pin.it`) — Downloads pin videos and images.
  - **Twitter / X** (`twitter.com`, `x.com`) — Downloads media with an optional timed auto-delete notice (`DELETE_MEDIA_TIME_LIMIT`).
- **On-Demand Audio Extraction** — Every downloaded video includes an inline **Extract Audio** button that queues an FFmpeg/MoviePy job to extract and send an `.m4a` audio track.
- **Media & Caption Caching** — Uploaded media messages are copied to a designated `MEDIA_CHANNEL` and indexed in PostgreSQL (`medias` table) by URL and quality so repeated requests are served directly from Telegram without re-downloading. Long descriptions (>500 characters) are stored and retrievable via an inline **Get Caption** button.
- **Background Worker Architecture** — Separates the Telethon bot listener (`bot`) from heavy download, info-fetching, and FFmpeg tasks executed by scalable **RQ** workers (`worker`) using **aiogram**.
- **Multilingual Localization (14 Languages)** — Built with GNU `gettext` and Babel (`en`, `fa`, `ru`, `hi`, `uz`, `pt`, `uk`, `kk`, `be`, `az`, `id`, `ku`, `tr`, `ar`), allowing each user to pick their language via `/setting`.
- **Group & Private Chat Support** — Works in both private DMs and group chats, with forced channel membership verification per user language region.
- **Admin Panel (`/admin` & `/stats`)**
  - Bot usage statistics (total users, today / 7-day / 30-day joins, channels, today's downloads)
  - Admin management (add, remove, list admins)
  - User management (ban, unban, inspect user details)
  - Region-scoped forced-join channel management (automatically notifies users who leave a required channel)
  - Direct messaging & broadcast (send or forward messages to a single user or all users)
- **Local Telegram Bot API Support** — Configurable `TELEGRAM_API_URL` for self-hosted Bot API servers.

---

## Tech Stack

- **Runtime & Packaging:** Python `>=3.13`, `uv` (or `pip` via `requirements.txt`)
- **Telegram Frameworks:** `telethon` (bot client & event handlers), `aiogram` (worker upload/download API client)
- **Queue & State:** `redis`, `rq` (background job queue & user step state)
- **Database & Migrations:** PostgreSQL (`psycopg2-binary`), `SQLAlchemy`, `alembic`
- **Media & Scraping:** `yt-dlp`, `ffmpeg` (`ffmpeg-python`, `moviepy`), `aiohttp`, `httpx`, `beautifulsoup4`
- **i18n:** `babel` (`pybabel` + `gettext`)
- **Containerization & Orchestration:** `Dockerfile`, Kubernetes manifests (`manifest-megadl.yaml`, `manifest-bestper.yaml`)

---

## Project Structure

```text
downloader-telegrambot/
├── alembic/                    # Alembic environment and database migrations
├── alembic.ini                 # Alembic configuration
├── bot/
│   ├── babel.cfg               # Babel extraction configuration
│   ├── buttons/                # Inline, reply keyboard, and command definitions
│   ├── downloaders/            # Platform downloaders (YouTube, Instagram, TikTok, SoundCloud, Pinterest, Twitter/X)
│   ├── functions/              # Filters, Redis step state, membership checks, gettext translator
│   ├── handlers/               # Telethon message, callback, and chat-action handlers
│   ├── locales/                # Translation catalogs (.po / .mo) for 14 languages
│   ├── models/                 # SQLAlchemy models (users, medias, channels, youtube_cookie)
│   ├── settings/               # Config (env loading), Telethon client, SQLAlchemy engine, logger
│   ├── utils/                  # Custom exceptions
│   ├── workers/
│   │   ├── queues.py           # RQ queue setup
│   │   ├── worker.py           # RQ worker entrypoint
│   │   └── task/               # Download, YouTube info, and audio extraction tasks
│   ├── main.py                 # Bot entrypoint
│   └── preflight.py            # Corrupted Telethon session cleanup check
├── Dockerfile                  # Multi-stage Docker image (bot + worker scripts)
├── manage_locales.sh           # Helper script to extract, update, and compile Babel translations
├── manifest-bestper.yaml       # Kubernetes deployment manifest
├── manifest-megadl.yaml        # Kubernetes deployment manifest
├── pyproject.toml              # Project metadata, dependencies, and script entrypoints
└── requirements.txt            # Pinned pip requirements
```

---

## Getting Started

### Prerequisites

- **Python 3.13+**
- **FFmpeg** installed on the system (`ffmpeg` & `ffprobe` in `PATH`)
- **PostgreSQL** database instance
- **Redis** server instance
- A Telegram **API ID & API Hash** from [my.telegram.org](https://my.telegram.org) and a **Bot Token** from [@BotFather](https://t.me/BotFather)
- A private/storage Telegram channel (`MEDIA_CHANNEL`) where the bot is an administrator

### Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/Arbabpouri/downloader-telegrambot.git
   cd downloader-telegrambot
   ```

2. **Install dependencies**

   Using `uv` (recommended):

   ```bash
   uv sync
   ```

   Or using `pip`:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Configure environment variables**

   Create a `.env` file in the project root using the variables listed in the [Configuration](#configuration) section.

4. **Compile translations**

   ```bash
   ./manage_locales.sh compile
   ```

5. **Run database migrations**

   ```bash
   uv run alembic upgrade head
   # or: alembic upgrade head
   ```

---

## Configuration

The bot loads configuration from environment variables (and `.env` via `python-dotenv`).

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `API_ID` | Yes | — | Telegram API ID from my.telegram.org |
| `API_HASH` | Yes | — | Telegram API Hash from my.telegram.org |
| `BOT_TOKEN` | Yes | — | Telegram Bot Token from @BotFather |
| `BOT_USERNAME` | Yes | — | Bot username without `@` |
| `BOT_NAME` | No | `Mega Downloader` | Display name used in media captions |
| `MEDIA_CHANNEL` | Yes | — | Telegram channel ID used to cache/store uploaded media |
| `POSTGRES_USER` | Yes | — | PostgreSQL username |
| `POSTGRES_PASSWORD` | Yes | — | PostgreSQL password |
| `POSTGRES_DB` | Yes | — | PostgreSQL database name |
| `DB_HOST` | Yes | — | PostgreSQL host |
| `DB_PORT` | Yes | — | PostgreSQL port |
| `REDIS_HOST` | No | `127.0.0.1` | Redis server host |
| `REDIS_PORT` | No | `6379` | Redis server port |
| `REDIS_DB` | No | `0` | Redis database index |
| `REDIS_PASSWORD` | No | `None` | Redis password (leave empty if none) |
| `QUEUE_NAME` | No | `downloads_tasks` | RQ queue name shared between bot and workers |
| `SESSION_NAME` | No | `Downloader` | Telethon session filename (and Redis step key prefix) |
| `SESSION_DIR` | No | `.` | Directory where the `.session` file is stored |
| `DEFAULT_ADMINS_USER_ID` | No* | `""` | Comma-separated Telegram user IDs seeded as admins on startup |
| `CHAT_ID_FOR_LOG` | No* | First `DEFAULT_ADMINS_USER_ID` | Chat ID for operational alerts (e.g., expired YouTube cookies). *Either `CHAT_ID_FOR_LOG` or `DEFAULT_ADMINS_USER_ID` must be set.* |
| `CREATOR_USER_ID` | No | `2056493966` | Creator Telegram user ID for system notifications |
| `SUPPORT_USERNAME` | No | `""` | Support username without `@` |
| `DELETE_MEDIA_TIME_LIMIT` | No | `60` | Delay (seconds) before auto-deleting Twitter/X media messages |
| `TELEGRAM_API_URL` | No | `https://api.telegram.org` | Telegram Bot API base URL (set to a local Bot API server if used) |
| `DEFAULT_LANGUAGE` | No | `en` | Fallback language code (`en`, `fa`, `ru`, `hi`, `uz`, `pt`, `uk`, `kk`, `be`, `az`, `id`, `ku`, `tr`, `ar`) |

---

## Usage

### Running Locally

Start both the **bot** and at least one **RQ worker** in separate terminals:

```bash
# Terminal 1: Start the Telethon bot (optionally run preflight first)
uv run python -m bot.preflight
uv run bot
```

```bash
# Terminal 2: Start the RQ background worker
uv run worker
```

*(If using a plain virtualenv without `uv`, run `python -m bot.main` and `python -m bot.workers.worker`.)*

### Running with Docker

Build the image (which includes `ffmpeg`, compiled locales, `/app/start.sh` for the bot, and `/app/rq.sh` for the worker):

```bash
docker build -t downloader-telegrambot .
```

Run the bot container and one or more worker containers sharing the same `.env`, PostgreSQL, and Redis instances:

```bash
# Bot container (runs preflight, compiles locales, runs Alembic migrations, starts bot)
docker run -d --name downloader-bot --env-file .env downloader-telegrambot

# Worker container
docker run -d --name downloader-worker --env-file .env downloader-telegrambot /app/rq.sh
```

### Bot Commands

| Command | Access | Description |
| --- | --- | --- |
| `/start` | All users | Register user, pick language on first launch, and open the main menu |
| `/setting` | All users | Change interface language / region |
| `/admin` | Admins | Open the inline admin management panel |
| `/stats` | Admins | Display user, channel, and daily download statistics (private & group chats) |
| `/addcookie` | Admins | Upload a `.txt` YouTube `cookies.txt` document (send as file caption) |

To download media, send any supported YouTube, Instagram, TikTok, SoundCloud, Pinterest, or Twitter/X URL directly to the bot or in a group where the bot is a member.

### Managing Translations

Use `manage_locales.sh` when adding or editing translatable strings:

```bash
./manage_locales.sh all      # Extract strings, update .po files, and compile .mo files
./manage_locales.sh compile  # Compile existing .po files to .mo
```
