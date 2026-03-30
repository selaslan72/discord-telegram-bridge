# Discord to Telegram Bridge

Forward selected Discord channel messages to Telegram in real time.

This project is useful for teams and communities that still rely on Discord for announcements but want a simpler Telegram-based notification flow. It is especially helpful when Discord access is inconvenient, blocked, or less practical for day-to-day monitoring.

## What It Does

- Relays messages from selected Discord channels into Telegram chats
- Stores routes in SQLite
- Lets you manage routes from Telegram commands
- Supports keyword-based filtering
- Includes Docker support for simple VPS deployment

## How It Works

1. Add your Discord bot to the servers you control or can manage
2. Add your Telegram bot to the target chat or group
3. Start the bridge on a VPS or local machine
4. Use Telegram commands to map a Discord channel to a Telegram chat
5. New Discord messages are forwarded to Telegram

## Good Fit

- Private communities with a Discord-first announcement flow
- Teams that want Telegram as a lighter notification layer
- Users who want one central Telegram stream for important Discord updates

## Important Limits

- The bot can only read servers and channels where it has been added and granted access
- It does not copy your personal Discord push notifications
- It cannot magically read random third-party servers where the bot is not present
- Discord buttons and some rich interactive elements do not map perfectly to Telegram

## Features

- `/routes` to list active bridges
- `/addroute <discord_channel_id> [telegram_chat_id] [keyword1,keyword2]`
- `/delroute <route_id>`
- `/reload` to refresh the route cache
- Persistent route storage in `SQLite`
- Docker deployment with a single `docker compose up -d --build`

## Quick Start

### 1. Clone and configure

```bash
git clone https://github.com/selaslan72/discord-telegram-bridge.git
cd discord-telegram-bridge
cp .env.example .env
```

Fill `.env`:

```env
DISCORD_BOT_TOKEN=your_discord_bot_token
TELEGRAM_BOT_TOKEN=your_telegram_bot_token
DATABASE_PATH=data/bridge.db
ADMIN_CHAT_IDS=123456789
LOG_LEVEL=INFO
```

`ADMIN_CHAT_IDS` is optional, but recommended for production. If left empty, any chat that can talk to the bot can try management commands.

### 2. Run with Docker

```bash
docker compose up -d --build
```

### 3. Or run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
python -m bridge.main
```

## Telegram Commands

- `/start` shows a basic status message
- `/help` lists available commands
- `/health` checks whether the bot is alive
- `/routes` lists current routes
- `/addroute <discord_channel_id> [telegram_chat_id] [keyword1,keyword2]` adds a route
- `/delroute <route_id>` removes a route
- `/reload` refreshes the in-memory route cache

Examples:

```text
/addroute 1155937477228507288
/addroute 1155937477228507288 -1001234567890
/addroute 1155937477228507288 -1001234567890 alpha,listing,airdrop
```

## Discord Setup

Your Discord bot should have at least:

- `View Channels`
- `Read Message History`
- `Send Messages`

In the Discord Developer Portal, you must also enable:

- `Message Content Intent`

Without that intent, Discord will reject message-content access and the bridge will not receive channel messages.

## Telegram Setup

- Create a bot with `@BotFather`
- Add the bot to the target Telegram group or channel
- Make sure it can send messages there
- Use your own Telegram chat ID in `ADMIN_CHAT_IDS` if you want to restrict bot management

## Deployment Notes

- The included `docker-compose.yml` is suitable for a small VPS deployment
- SQLite data is stored under `data/bridge.db`
- The bridge is designed to stay online continuously, so a VPS is a better fit than GitHub Actions

## Recommended Production Flow

If you want to aggregate many sources:

1. Create a dedicated Discord channel like `#announcements`
2. Forward or collect approved sources into that channel
3. Bridge only that channel into Telegram

This keeps your Telegram feed clean and makes routing easier to manage.

## Security Notes

- Never commit your real `.env`
- Rotate tokens immediately if they were ever exposed
- Prefer using a restricted `ADMIN_CHAT_IDS` value in production

## Roadmap

- Route editing from Telegram
- Better filtering options
- Channel name lookups
- Multi-source announcement collectors
- Admin dashboard
