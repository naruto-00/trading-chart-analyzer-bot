"""TradingView technical-analysis integration."""

import logging
from dataclasses import dataclass
from typing import Any

from tradingview_ta import Interval, TA_Handler

logger = logging.getLogger(__name__)

INTERVALS: dict[str, str] = {
    "1m": Interval.INTERVAL_1_MINUTE,
    "5m": Interval.INTERVAL_5_MINUTES,
    "15m": Interval.INTERVAL_15_MINUTES,
    "30m": Interval.INTERVAL_30_MINUTES,
    "1h": Interval.INTERVAL_1_HOUR,
    "2h": Interval.INTERVAL_2_HOURS,
    "4h": Interval.INTERVAL_4_HOURS,
    "1d": Interval.INTERVAL_1_DAY,
    "1w": Interval.INTERVAL_1_WEEK,
    "1M": Interval.INTERVAL_1_MONTH,
}


class MarketDataError(Exception):
    """A user-facing market-data error."""


@dataclass(frozen=True)
class MarketAnalysis:
    """Structured TradingView analysis response."""

    symbol: str
    exchange: str
    interval: str
    summary: dict[str, Any]
    oscillators: dict[str, Any]
    moving_averages: dict[str, Any]
    indicators: dict[str, Any]


def map_interval(interval: str) -> str:
    """Map a friendly interval to the TradingView TA constant."""
    normalized = interval.strip()
    try:
        return INTERVALS[normalized]
    except KeyError as exc:
        supported = ", ".join(INTERVALS)
        raise ValueError(
            f"Unknown interval '{interval}'. Supported intervals: {supported}"
        ) from exc


def get_analysis(
    symbol: str,
    exchange: str,
    screener: str,
    interval: str,
) -> MarketAnalysis:
    """Fetch a technical analysis snapshot from TradingView."""
    clean_symbol = symbol.strip().upper()
    if not clean_symbol:
        raise MarketDataError("Please provide a trading symbol, such as BTCUSDT.")
    try:
        tv_interval = map_interval(interval)
        handler = TA_Handler(
            symbol=clean_symbol,
            exchange=exchange.upper(),
            screener=screener.lower(),
            interval=tv_interval,
            timeout=10,
        )
        analysis = handler.get_analysis()
        return MarketAnalysis(
            symbol=clean_symbol,
            exchange=exchange.upper(),
            interval=interval,
            summary=dict(analysis.summary),
            oscillators=dict(analysis.oscillators),
            moving_averages=dict(analysis.moving_averages),
            indicators=dict(analysis.indicators),
        )
    except ValueError:
        raise
    except Exception as exc:
        logger.warning("TradingView request failed for %s: %s", clean_symbol, exc)
        raise MarketDataError(
            f"Could not fetch data for {clean_symbol}. Check the symbol and try again."
        ) from exc


def _value(data: dict[str, Any], key: str) -> Any:
    return data.get(key)


def _format_value(value: Any) -> str:
    if value is None:
        return "n/a"
    if isinstance(value, float):
        return f"{value:.6g}"
    return str(value)


def format_analysis(result: MarketAnalysis) -> str:
    """Format a market analysis for Telegram."""
    summary = result.summary
    oscillator = result.oscillators
    moving_averages = result.moving_averages
    indicators = result.indicators
    recommendation = _value(summary, "RECOMMENDATION") or "NEUTRAL"
    lines = [
        f"📊 {result.exchange}:{result.symbol} ({result.interval})",
        "",
        f"Overall: {recommendation}",
        (
            "Signals — "
            f"BUY: {_format_value(_value(summary, 'BUY'))} | "
            f"SELL: {_format_value(_value(summary, 'SELL'))} | "
            f"NEUTRAL: {_format_value(_value(summary, 'NEUTRAL'))}"
        ),
        (
            "Oscillators: "
            f"{_format_value(_value(oscillator, 'RECOMMENDATION'))}"
        ),
        (
            "Moving averages: "
            f"{_format_value(_value(moving_averages, 'RECOMMENDATION'))}"
        ),
        f"RSI: {_format_value(_value(indicators, 'RSI'))}",
        (
            "MACD: "
            f"{_format_value(_value(indicators, 'MACD.macd'))} / "
            f"signal {_format_value(_value(indicators, 'MACD.signal'))}"
        ),
        f"Current close: {_format_value(_value(indicators, 'close'))}",
        "",
        "This is technical information, not financial advice.",
    ]
    return "\n".join(lines)
