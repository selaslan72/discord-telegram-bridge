# Discord to Telegram Bridge

Discord'daki izinli kanal mesajlarini Telegram'a anlik ileten hafif bir bridge botu.

## Neler Yapar

- Belirli Discord kanallarini Telegram chat'lerine relay eder
- Kanal bazli filtre uygular
- Mesaj, ek dosya ve embed ozetlerini Telegram'a yollar
- Tek bot ile birden fazla kanal eslemesini yonetir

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
cp config/routes.example.json config/routes.json
```

`.env` icine tokenlari yerlestir:

- `DISCORD_BOT_TOKEN`
- `TELEGRAM_BOT_TOKEN`
- `ROUTES_FILE`

## Route Yapisi

`config/routes.json` dosyasi bir dizi obje icerir:

```json
[
  {
    "discord_channel_id": 123456789012345678,
    "telegram_chat_id": -1001234567890,
    "allow_bot_messages": false,
    "keyword_filters": [],
    "require_everyone_or_here": false
  }
]
```

### Alanlar

- `discord_channel_id`: Takip edilecek Discord kanal ID'si
- `telegram_chat_id`: Mesajin gidecegi Telegram kanal/grup ID'si
- `allow_bot_messages`: `true` ise bot mesajlari da iletilir
- `keyword_filters`: Bos degilse, sadece bu kelimeleri iceren mesajlar iletilir
- `require_everyone_or_here`: `true` ise sadece `@everyone` veya `@here` mention'li mesajlar iletilir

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

## Sonraki Adimlar

- Telegram komutlari ile route yonetimi
- SQLite ile dinamik config
- Docker image
- Admin panel

