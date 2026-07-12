"""OpenAI vision-based chart analysis."""

import base64
import logging

from openai import OpenAI

from bot.config import load_config

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a careful technical-analysis assistant.
Analyze only what is visibly present in the supplied trading chart image.
Identify the chart type and timeframe if visible, trend direction, support and
resistance, notable candlestick or chart patterns, and visible indicators.
Provide a concise technical read with uncertainty where appropriate. Explicitly
state that this is NOT financial advice and that you cannot see information
beyond the image. Do not invent values or indicators that are not visible."""


def analyze_chart_image(
    image_bytes: bytes,
    mime_type: str,
    user_note: str | None = None,
) -> str:
    """Analyze a chart image with an OpenAI-compatible vision model."""
    config = load_config()
    encoded = base64.b64encode(image_bytes).decode("ascii")
    user_text = user_note.strip() if user_note and user_note.strip() else (
        "Please analyze this chart."
    )
    try:
        if config.openai_base_url:
            client = OpenAI(
                api_key=config.openai_api_key,
                base_url=config.openai_base_url,
            )
        else:
            client = OpenAI(api_key=config.openai_api_key)
        response = client.chat.completions.create(
            model=config.openai_model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": user_text},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{mime_type};base64,{encoded}"
                            },
                        },
                    ],
                },
            ],
            max_tokens=800,
        )
        content = response.choices[0].message.content
        if not content:
            raise RuntimeError("The vision model returned an empty response.")
        return content
    except Exception as exc:
        logger.exception("Chart image analysis failed")
        raise RuntimeError(
            "I couldn't analyze that chart right now. Please try again later."
        ) from exc
