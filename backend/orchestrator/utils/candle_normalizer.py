def normalize_candle(candle: dict) -> dict:
    """
    Guarantees every candle contains a strict schema of required OHLC metrics.
    If any fields are missing, they are automatically calculated.
    """
    if not isinstance(candle, dict):
        raise ValueError("Candle must be a dictionary.")

    # Base OHLC
    open_p = float(candle.get('open', 0.0))
    close_p = float(candle.get('close', 0.0))
    # High must at least encompass open/close
    high_p = float(candle.get('high', max(open_p, close_p)))
    low_p = float(candle.get('low', min(open_p, close_p)))

    # Guarantee correctness (if raw data had low > high, clamp it)
    high_p = max(high_p, open_p, close_p)
    low_p = min(low_p, open_p, close_p)

    rng = float(candle.get('range', high_p - low_p))
    if rng < 0:
        rng = abs(rng)
        
    body = float(candle.get('body', abs(close_p - open_p)))
    
    # Calculate percentages
    if 'body_percent' in candle:
        body_percent = float(candle['body_percent'])
    else:
        body_percent = (body / rng * 100.0) if rng > 0 else 0.0

    bullish = bool(candle.get('bullish', close_p > open_p))
    bearish = bool(candle.get('bearish', open_p > close_p))

    # Wicks
    upper_wick = high_p - max(open_p, close_p)
    lower_wick = min(open_p, close_p) - low_p
    
    upper_wick_percent = (upper_wick / rng * 100.0) if rng > 0 else 0.0
    lower_wick_percent = (lower_wick / rng * 100.0) if rng > 0 else 0.0

    volume = float(candle.get('volume', 0.0))

    return {
        'index': candle.get('index', 0),
        'timestamp': candle.get('timestamp', ''),
        'open': open_p,
        'high': high_p,
        'low': low_p,
        'close': close_p,
        'range': rng,
        'body': body,
        'body_percent': body_percent,
        'bullish': bullish,
        'bearish': bearish,
        'upper_wick': upper_wick,
        'lower_wick': lower_wick,
        'upper_wick_percent': upper_wick_percent,
        'lower_wick_percent': lower_wick_percent,
        'volume': volume
    }

def normalize_history(candles: list) -> list:
    """Normalizes an entire array of candles."""
    if not isinstance(candles, list):
        raise ValueError("OHLC history must be a list.")
    
    return [normalize_candle(c) for c in candles]
