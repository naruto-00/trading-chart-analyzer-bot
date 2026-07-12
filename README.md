# Trading Chart Analyzer Bot

A Telegram bot that analyzes chart screenshots with an OpenAI vision model and
fetches live TradingView technical-analysis summaries for market symbols.

## Setup

Requires Python 3.10 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Create a Telegram bot with [@BotFather](https://t.me/BotFather), use `/newbot`,
and put the token it provides in `TELEGRAM_BOT_TOKEN`. Add an OpenAI API key to
`OPENAI_API_KEY`. The remaining environment variables are optional; see
`.env.example`.

## Run

```bash
python -m bot.main
```

## Usage

- Send a chart screenshot as a photo for an AI technical read.
- Type a symbol such as `BTCUSDT` for live TradingView analysis.
- Use `/analyze BTCUSDT`.
- Optionally specify interval, exchange, and screener:
  `/analyze BTCUSDT 4h BINANCE crypto`.
- `/start` and `/help` show the usage guide.

Supported intervals include `1m`, `5m`, `15m`, `30m`, `1h`, `2h`, `4h`, `1d`,
`1w`, and `1M`.

## Disclaimer

This bot provides educational technical information only. Its output is **not
financial advice**, is not a recommendation to buy or sell, and may be
incomplete or inaccurate. The vision analysis cannot see information beyond the
uploaded image. Always do your own research and consult a qualified
professional.
