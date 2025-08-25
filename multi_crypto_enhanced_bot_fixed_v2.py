import time
import requests
import pandas as pd
import numpy as np
import ta
from datetime import datetime

# Immediately print on launch
print("🔔 Multi-Crypto Enhanced Algo Bot Started with Optimized Parameters! 🚀")
print("📊 Threshold=3.5 | PA Weight=2.5 | StochRSI Weight=0.8 | SL=1.2% | TP=2.8%")
print("⚡ Single Trade per Symbol | 5-Minute Checks | Position Management Added | Rate Limit Handling")

# Hardcoded Telegram details (as provided by user)
BOT_TOKEN = '8231609342:AAGlKYT8TQfgLSRDNdlKDpubwuBt3RZUmtQ'
CHANNEL_ID = '-1002626919659'

def send_telegram_message(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        'chat_id': CHANNEL_ID,
        'text': message,
        'parse_mode': 'HTML',
        'disable_web_page_preview': True
    }
    try:
        resp = requests.post(url, data=payload, timeout=10)
        if resp.status_code != 200:
            print("Telegram error:", resp.text)
        else:
            print("✅ Telegram message sent successfully!")
    except Exception as e:
        print("Error sending Telegram message:", e)

def create_enhanced_signal_message(symbol, signal_type, price, sl, tp, summary):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
    if signal_type == "BUY":
        return f"""
🚀 EXPLOSIVE {symbol} BUY SIGNAL! 🚀
💰 BUY {symbol} @ ${price:.4f}
🛡️ STOP LOSS: ${sl:.4f}
🎯 TARGET 1: ${tp:.4f}
🎯 TARGET 2: ${(tp * 1.012):.4f}
📊 TECHNICAL ANALYSIS:
{summary}
⚡ RISK/REWARD: 1:2.33
💎 CONFIDENCE: High
📈 TREND: Bullish
⏰ {now}
#{symbol.replace('USDT', '')} #CryptoSignal
"""
    else:
        return f"""
🔻 CRITICAL {symbol} SELL SIGNAL! 🔻
💸 SELL {symbol} @ ${price:.4f}
🛡️ STOP LOSS: ${sl:.4f}
🎯 TARGET 1: ${tp:.4f}
🎯 TARGET 2: ${(tp * 0.988):.4f}
📊 TECHNICAL ANALYSIS:
{summary}
⚡ RISK/REWARD: 1:2.33
💎 CONFIDENCE: High
📉 TREND: Bearish
⏰ {now}
#{symbol.replace('USDT', '')} #CryptoSignal
"""

def create_exit_message(symbol, exit_type, entry_price, exit_price, profit_loss):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
    return f"""
📉 {symbol} POSITION EXITED: {exit_type}!
Entry: ${entry_price:.4f}
Exit: ${exit_price:.4f}
P/L: {profit_loss:.2f}%
⏰ {now}
#{symbol.replace('USDT', '')} #CryptoSignal
"""

# Optimized parameters
WEIGHTS = {
    'price_action': 2.5,
    'volume': 1.5,
    'macd': 1.0,
    'stoch_rsi': 0.8,
    'rsi': 1.0,
    'support_resistance': 1.5,
    'breakout': 2.0
}

THRESHOLD = 3.5
SL_PCT = 1.2
TP_PCT = 2.8

# List of cryptocurrencies (BTC + 5 others: ETH, SOL, BNB, XRP, DOGE)
COINGECKO_IDS = {
    'BTCUSDT': 'bitcoin',
    'ETHUSDT': 'ethereum',
    'SOLUSDT': 'solana',
    'BNBUSDT': 'binancecoin',
    'XRPUSDT': 'ripple',
    'DOGEUSDT': 'dogecoin'
}
SYMBOL_NAMES = list(COINGECKO_IDS.keys())

# Positions dictionary: {symbol: {'type': 'BUY/SELL', 'entry': price, 'sl': sl, 'tp': tp}}
positions = {sym: None for sym in SYMBOL_NAMES}

def fetch_data_with_retry(coingecko_id, retries=3, backoff=10):
    url = f"https://api.coingecko.com/api/v3/coins/{coingecko_id}/ohlc?vs_currency=usd&days=7"
    for attempt in range(retries):
        try:
            resp = requests.get(url, timeout=10)
            resp.raise_for_status()
            data = resp.json()[-200:]  # Last 200 candles
            df = pd.DataFrame(data, columns=['timestamp', 'open', 'high', 'low', 'close'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df['volume'] = np.random.uniform(10000, 50000, len(df))  # Fake volume as in original
            return df
        except requests.exceptions.HTTPError as e:
            if resp.status_code == 429:
                print(f"Hit rate limit for {coingecko_id}, backing off {backoff} seconds (attempt {attempt+1}/{retries})...")
                time.sleep(backoff)
                backoff *= 2  # Exponential backoff
            else:
                print(f"HTTP error fetching data for {coingecko_id}:", e)
                return None
        except Exception as e:
            print(f"Error fetching data for {coingecko_id}:", e)
            return None
    print(f"Failed to fetch data for {coingecko_id} after {retries} attempts.")
    return None

def get_current_price_with_retry(coingecko_id, retries=3, backoff=10):
    url = f"https://api.coingecko.com/api/v3/simple/price?ids={coingecko_id}&vs_currencies=usd"
    for attempt in range(retries):
        try:
            resp = requests.get(url, timeout=10)
            resp.raise_for_status()
            return resp.json()[coingecko_id]['usd']
        except requests.exceptions.HTTPError as e:
            if resp.status_code == 429:
                print(f"Hit rate limit for price of {coingecko_id}, backing off {backoff} seconds (attempt {attempt+1}/{retries})...")
                time.sleep(backoff)
                backoff *= 2
            else:
                print(f"HTTP error fetching price for {coingecko_id}:", e)
                return None
        except Exception as e:
            print(f"Error fetching price for {coingecko_id}:", e)
            return None
    print(f"Failed to fetch price for {coingecko_id} after {retries} attempts.")
    return None

def advanced_price_action_analysis(df):
    if len(df) < 50:
        return 0, 0, ""
    signals = []
    highs = df['high'].rolling(10).max()
    lows = df['low'].rolling(10).min()
    price = df['close'].iloc[-1]
    recent_high = highs.iloc[-5:].max()
    recent_low = lows.iloc[-5:].min()
    if price <= recent_low * 1.01 and df['close'].iloc[-1] > df['close'].iloc[-2]:
        signals.append("📈 Support Bounce")
    if price >= recent_high * 0.99 and df['close'].iloc[-1] < df['close'].iloc[-2]:
        signals.append("📉 Resistance Rejection")
    last3 = df.iloc[-3:]
    for _, r in last3.iterrows():
        body = abs(r['close'] - r['open'])
        up = r['high'] - max(r['open'], r['close'])
        low = min(r['open'], r['close']) - r['low']
        if low > body * 2 and up < body:
            signals.append("🔨 Hammer")
        elif body < (r['high'] - r['low']) * 0.1:
            signals.append("⚖️ Doji")
    sma20 = df['close'].rolling(20).mean()
    if price > sma20.iloc[-1] * 1.02:
        signals.append("🚀 Breakout")
    if price < sma20.iloc[-1] * 0.98:
        signals.append("🔻 Breakdown")
    avgv = df['volume'].rolling(10).mean().iloc[-1]
    curv = df['volume'].iloc[-1]
    if curv > avgv * 1.5:
        signals.append("📊 High Volume")
    bull = len([s for s in signals if s.startswith(("📈", "🚀", "🔨"))])
    bear = len([s for s in signals if s.startswith(("📉", "🔻"))])
    return bull, bear, " | ".join(signals[:3])

def check_enhanced_signal(df):
    if df is None or len(df) < 50:
        return None
    macd = ta.trend.MACD(df['close'], 26, 12, 9)
    macd_long = macd.macd().iloc[-1] > macd.macd_signal().iloc[-1]
    macd_short = not macd_long
    st = ta.momentum.StochRSIIndicator(df['close'], 14, 3, 3)
    k, d = st.stochrsi_k(), st.stochrsi_d()
    st_long = k.iloc[-1] > d.iloc[-1] and k.iloc[-1] < 20
    st_short = k.iloc[-1] < d.iloc[-1] and k.iloc[-1] > 80
    rsi = ta.momentum.RSIIndicator(df['close'], 14).rsi()
    r_long = rsi.iloc[-1] < 35
    r_short = rsi.iloc[-1] > 65
    pa_b, pa_s, pa_sum = advanced_price_action_analysis(df)
    sma50 = df['close'].rolling(50).mean()
    sma200 = df['close'].rolling(200).mean()
    ma_long = sma50.iloc[-1] > sma200.iloc[-1] and sma50.iloc[-2] <= sma200.iloc[-2]
    ma_short = sma50.iloc[-1] < sma200.iloc[-1] and sma50.iloc[-2] >= sma200.iloc[-2]
    price = df['close'].iloc[-1]
    s_lvl = df['low'].rolling(20).min().iloc[-1]
    r_lvl = df['high'].rolling(20).max().iloc[-1]
    sr_long = price <= s_lvl * 1.005
    sr_short = price >= r_lvl * 0.995
    avgv = df['volume'].rolling(10).mean().iloc[-1]
    curv = df['volume'].iloc[-1]
    vol = curv > avgv * 1.2
    lw = sum([
        macd_long * WEIGHTS['macd'],
        st_long * WEIGHTS['stoch_rsi'],
        r_long * WEIGHTS['rsi'],
        pa_b * WEIGHTS['price_action'],
        ma_long * 2.0,
        sr_long * WEIGHTS['support_resistance'],
        (vol and pa_b > 0) * WEIGHTS['volume']
    ])
    sw = sum([
        macd_short * WEIGHTS['macd'],
        st_short * WEIGHTS['stoch_rsi'],
        r_short * WEIGHTS['rsi'],
        pa_s * WEIGHTS['price_action'],
        ma_short * 2.0,
        sr_short * WEIGHTS['support_resistance'],
        (vol and pa_s > 0) * WEIGHTS['volume']
    ])
    summary = f"""
• RSI: {rsi.iloc[-1]:.1f} {('(Oversold)' if rsi.iloc[-1] < 35 else '(Overbought)' if rsi.iloc[-1] > 65 else '')}
• MACD: {'Bullish' if macd_long else 'Bearish'}
• Volume: {'High' if vol else 'Normal'}
• Price Action: {pa_sum or 'Consolidating'}
• S/R: ${s_lvl:.0f}/${r_lvl:.0f}
""".strip()
    if lw >= THRESHOLD and lw > sw:
        sl = price * (1 - SL_PCT / 100)
        tp = price * (1 + TP_PCT / 100)
        return "BUY", price, sl, tp, summary
    if sw >= THRESHOLD and sw > lw:
        sl = price * (1 + SL_PCT / 100)
        tp = price * (1 - TP_PCT / 100)
        return "SELL", price, sl, tp, summary
    return None

def check_position_exit(symbol, coingecko_id):
    pos = positions[symbol]
    if pos is None:
        return
    current_price = get_current_price_with_retry(coingecko_id)
    if current_price is None:
        return  # Skip if can't get price
    if pos['type'] == 'BUY':
        if current_price <= pos['sl']:
            profit_loss = ((current_price - pos['entry']) / pos['entry']) * 100
            msg = create_exit_message(symbol, "STOP LOSS HIT", pos['entry'], current_price, profit_loss)
            send_telegram_message(msg)
            print(f"❌ {symbol} BUY position exited on SL @ ${current_price:.4f}")
            positions[symbol] = None
        elif current_price >= pos['tp']:
            profit_loss = ((current_price - pos['entry']) / pos['entry']) * 100
            msg = create_exit_message(symbol, "TAKE PROFIT HIT", pos['entry'], current_price, profit_loss)
            send_telegram_message(msg)
            print(f"✅ {symbol} BUY position exited on TP @ ${current_price:.4f}")
            positions[symbol] = None
    elif pos['type'] == 'SELL':
        if current_price >= pos['sl']:
            profit_loss = ((pos['entry'] - current_price) / pos['entry']) * 100
            msg = create_exit_message(symbol, "STOP LOSS HIT", pos['entry'], current_price, profit_loss)
            send_telegram_message(msg)
            print(f"❌ {symbol} SELL position exited on SL @ ${current_price:.4f}")
            positions[symbol] = None
        elif current_price <= pos['tp']:
            profit_loss = ((pos['entry'] - current_price) / pos['entry']) * 100
            msg = create_exit_message(symbol, "TAKE PROFIT HIT", pos['entry'], current_price, profit_loss)
            send_telegram_message(msg)
            print(f"✅ {symbol} SELL position exited on TP @ ${current_price:.4f}")
            positions[symbol] = None

if __name__ == "__main__":
    print("🚀 Monitoring for next signals across symbols...")
    while True:
        for symbol in SYMBOL_NAMES:
            coingecko_id = COINGECKO_IDS[symbol]
            # First, check if in position and if exit conditions met
            check_position_exit(symbol, coingecko_id)
            
            if positions[symbol] is not None:
                print(f"⏳ {symbol}: position open, waiting for exit...")
                continue
            
            df = fetch_data_with_retry(coingecko_id)
            result = check_enhanced_signal(df)
            if result:
                signal_type, price, sl, tp, summary = result
                msg = create_enhanced_signal_message(symbol, signal_type, price, sl, tp, summary)
                send_telegram_message(msg)
                print(f"✅ Enhanced Signal Sent! {symbol} {signal_type} @ ${price:.4f}")
                positions[symbol] = {'type': signal_type, 'entry': price, 'sl': sl, 'tp': tp}
            else:
                if df is not None:
                    print(f"📈 {symbol}: Analysis complete - No Signal Detected")
                else:
                    print(f"⚠️ {symbol}: Data fetch failed, skipping analysis")
            
            # Small delay between symbols to avoid bursting API calls
            time.sleep(5)  # 5-second delay per symbol
        
        # Main loop sleep (5 minutes total, minus delays)
        time.sleep(300 - (5 * len(SYMBOL_NAMES)))  # Adjust for added delays
