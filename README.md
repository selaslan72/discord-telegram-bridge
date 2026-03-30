# Discord to Telegram Bridge

Discord'daki izinli kanal mesajlarini Telegram'a anlik ileten ve Telegram uzerinden yonetilebilen bridge botu.

## Neler Yapar

- Belirli Discord kanallarini Telegram chat'lerine relay eder
- SQLite ile route'lari kalici saklar
- Telegram komutlari ile route ekleme, silme ve listeleme yapar
- Kanal bazli filtre uygular
- Mesaj, ek dosya ve embed ozetlerini Telegram'a yollar
- Docker ile tek komutta calisabilir

## Sinirlar

- Sadece botun eklendigi ve okuma izni oldugu sunucularda calisir
- Kullanici hesabinin tum native Discord bildirimlerini kopyalamaz
- Discord butonlari ve bazi ozel embed davranislari Telegram'da birebir korunmaz

## Kurulum

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env
```

`.env` icine tokenlari yerlestir:

- `DISCORD_BOT_TOKEN`
- `TELEGRAM_BOT_TOKEN`
- `DATABASE_PATH`
- `ADMIN_CHAT_IDS`

`ADMIN_CHAT_IDS` bos birakilirsa komutlari bota yazabilen herkes route yonetebilir. Uretimde bunu hedef Telegram grup veya kendi chat ID'in ile doldurman daha guvenli olur.

## Telegram Komutlari

- `/start`
- `/help`
- `/health`
- `/routes`
- `/addroute <discord_channel_id> [telegram_chat_id] [keyword1,keyword2]`
- `/delroute <route_id>`
- `/reload`

Varsayilan davranis:

- `telegram_chat_id` girmezsen route komutu yazdigin mevcut chat'e eklenir
- `keyword1,keyword2` verirsen sadece bu kelimeleri iceren mesajlar gecer
- Bu ilk surumde `allow_bot_messages` ve `require_everyone_or_here` alanlari DB'de var, ama Telegram komutlarindan henuz acilip kapanmiyor

## Discord Bot Izinleri

Botta en az su izinler olmali:

- View Channels
- Read Message History
- Send Messages

Gateway intents tarafinda `Message Content Intent` acik olmali.

## Telegram Tarafi

Botu hedef grup/kanala ekle ve mesaj gonderebileceginden emin ol. Kanal/grup ID'sini Bot API araclariyla veya log'layarak bulabilirsin.

## Calistirma

```bash
python -m bridge.main
```

## Docker

```bash
cp .env.example .env
docker compose up --build -d
```

SQLite verisi `data/bridge.db` altinda kalici tutulur.

## Sonraki Adimlar

- Admin panel
- Discord kanal adlarini otomatik cozme
- Route duzenleme komutlari
