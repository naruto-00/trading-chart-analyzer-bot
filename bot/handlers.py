"""Telegram command and message handlers."""

import asyncio
import logging
import re
from typing import Any

from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import ContextTypes

from bot.market_data import MarketDataError, format_analysis, get_analysis
from bot.vision import analyze_chart_image

logger = logging.getLogger(__name__)
SYMBOL_PATTERN = re.compile(r"^[A-Za-z0-9._:/-]{2,20}$")


def _config(context: ContextTypes.DEFAULT_TYPE) -> Any:
    return context.application.bot_data["config"]


def _help_text() -> str:
    return (
        "Send a chart screenshot for an AI technical read, or type a symbol "
        "such as BTCUSDT for live TradingView analysis.\n\n"
        "Examples:\n"
        "/analyze BTCUSDT\n"
        "/analyze BTCUSDT 4h BINANCE crypto\n\n"
        "Available: /start, /help, /analyze SYMBOL [interval] [exchange] "
        "[screener]"
    )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /start."""
    if update.message:
        await update.message.reply_text(
            "Welcome! I analyze trading charts and market symbols.\n\n" + _help_text()
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /help."""
    if update.message:
        await update.message.reply_text(_help_text())


async def _run_market_analysis(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    symbol: str,
    interval: str | None = None,
    exchange: str | None = None,
    screener: str | None = None,
) -> None:
    if not update.message:
        return
    config = _config(context)
    await update.message.chat.send_action(ChatAction.TYPING)
    try:
        result = await asyncio.to_thread(
            get_analysis,
            symbol,
            exchange or config.tv_default_exchange,
            screener or config.tv_default_screener,
            interval or config.tv_default_interval,
        )
        await update.message.reply_text(format_analysis(result))
    except ValueError as exc:
        await update.message.reply_text(str(exc))
    except MarketDataError as exc:
        await update.message.reply_text(str(exc))


async def analyze_command(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Handle /analyze SYMBOL [interval] [exchange] [screener]."""
    if not update.message:
        return
    args = context.args
    if not args:
        await update.message.reply_text(
            "Usage: /analyze SYMBOL [interval] [exchange] [screener]"
        )
        return
    if len(args) > 4:
        await update.message.reply_text(
            "Usage: /analyze SYMBOL [interval] [exchange] [screener]"
        )
        return
    interval = args[1] if len(args) > 1 else None
    exchange = args[2] if len(args) > 2 else None
    screener = args[3] if len(args) > 3 else None
    await _run_market_analysis(
        update,
        context,
        args[0],
        interval,
        exchange,
        screener,
    )


async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Download and analyze the largest photo in a message."""
    if not update.message or not update.message.photo:
        return
        await update.message.chat.send_action(ChatAction.UPLOAD_PHOTO)
    try:
        photo_file = await update.message.photo[-1].get_file()
        image_bytes = bytes(await photo_file.download_as_bytearray())
        result = await asyncio.to_thread(
            analyze_chart_image,
            image_bytes,
            "image/jpeg",
            update.message.caption,
        )
        await update.message.reply_text(result)
    except RuntimeError as exc:
        await update.message.reply_text(str(exc))


async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Treat short symbol-like text as a market query."""
    if not update.message or not update.message.text:
        return
    text = update.message.text.strip()
    if SYMBOL_PATTERN.fullmatch(text) and any(char.isupper() for char in text):
        await _run_market_analysis(update, context, text)
    else:
        await update.message.reply_text(
            "I didn't recognize that. Send a chart image or type a symbol like BTCUSDT."
        )


async def error_handler(
    update: object, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Log unexpected errors and give the user a friendly response."""
    logger.exception("Unhandled Telegram error", exc_info=context.error)
    if isinstance(update, Update) and update.effective_message:
        await update.effective_message.reply_text(
            "Something went wrong while processing your request. Please try again."
        )
