from types import SimpleNamespace

import pytest

from bot import market_data
from bot.market_data import MarketDataError, format_analysis, get_analysis, map_interval


def test_interval_mapping() -> None:
    assert map_interval("1h") == market_data.Interval.INTERVAL_1_HOUR
    assert map_interval("4h") == market_data.Interval.INTERVAL_4_HOURS
    with pytest.raises(ValueError, match="Unknown interval"):
        map_interval("9h")


def test_get_analysis_and_format(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_analysis = SimpleNamespace(
        summary={"RECOMMENDATION": "BUY", "BUY": 12, "SELL": 3, "NEUTRAL": 5},
        oscillators={"RECOMMENDATION": "BUY"},
        moving_averages={"RECOMMENDATION": "STRONG_BUY"},
        indicators={
            "RSI": 61.2,
            "MACD.macd": 100.5,
            "MACD.signal": 92.1,
            "close": 65000.0,
        },
    )

    class FakeHandler:
        def __init__(self, **kwargs: str) -> None:
            assert kwargs["interval"] == market_data.Interval.INTERVAL_1_HOUR

        def get_analysis(self) -> SimpleNamespace:
            return fake_analysis

    monkeypatch.setattr(market_data, "TA_Handler", FakeHandler)
    result = get_analysis("btcusdt", "binance", "crypto", "1h")
    output = format_analysis(result)
    assert "Overall: BUY" in output
    assert "BUY: 12" in output
    assert "Moving averages: STRONG_BUY" in output
    assert "RSI: 61.2" in output
    assert "Current close: 65000" in output


def test_get_analysis_handles_network_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail(**kwargs: str) -> None:
        raise ConnectionError("offline")

    monkeypatch.setattr(market_data, "TA_Handler", fail)
    with pytest.raises(MarketDataError, match="Could not fetch data"):
        get_analysis("BTCUSDT", "BINANCE", "crypto", "1h")
