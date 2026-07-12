# Deployment

This bot uses Telegram long-polling, so it is an always-on **worker process**,
not a web service. It does not listen on a port and does not need a port
exposed or an HTTP health check.

## Docker

Build the image from the project root:

```bash
docker build -t tcab .
```

Run it with the required environment variables:

```bash
docker run --rm \
  -e TELEGRAM_BOT_TOKEN="your_botfather_token" \
  -e OPENAI_API_KEY="your_openai_api_key" \
  tcab
```

The container requires `TELEGRAM_BOT_TOKEN` and `OPENAI_API_KEY`. Optional
configuration variables are:

- `OPENAI_MODEL` (default: `gpt-4o`)
- `OPENAI_BASE_URL`
- `TV_DEFAULT_EXCHANGE` (default: `BINANCE`)
- `TV_DEFAULT_SCREENER` (default: `crypto`)
- `TV_DEFAULT_INTERVAL` (default: `1h`)

Do not put secrets in the image or commit them to the repository. Configure
them as environment variables or through your hosting platform's secret
manager.

## Worker platforms

Platforms that support a `Procfile` can use the following worker command:

```text
worker: python -m bot.main
```

Configure the same required and optional environment variables there. Select a
worker/background-process service rather than a web service; no ports should be
exposed.
