
import yfinance as yf
import pandas as pd
import json
from datetime import datetime, timezone

COMMODITIES = {
    "Oro": "GC=F",
    "Argento": "SI=F",
    "Platino": "PL=F",
    "Palladio": "PA=F",
    "Rame": "HG=F",
    "Petrolio WTI": "CL=F",
    "Brent": "BZ=F",
    "Gas Naturale": "NG=F",
    "Mais": "ZC=F",
    "Grano": "ZW=F",
    "Soia": "ZS=F",
    "Caffe": "KC=F",
    "Cacao": "CC=F",
    "Zucchero": "SB=F",
    "Cotone": "CT=F",
    "Avena": "ZO=F"
}

results = []

for name, symbol in COMMODITIES.items():
    try:
        print(f"Scanning {name} ({symbol})...")

        data = yf.download(
            symbol,
            period="3mo",
            interval="1d",
            progress=False,
            auto_adjust=True
        )

        if data.empty or len(data) < 22:
            print("Dati insufficienti")
            continue

        close = data["Close"]

        # Compatibilita con eventuali colonne MultiIndex
        if isinstance(close, pd.DataFrame):
            close = close.iloc[:, 0]

        ema20 = close.ewm(span=20, adjust=False).mean()

        previous_close = float(close.iloc[-2])
        current_close = float(close.iloc[-1])
        previous_ema = float(ema20.iloc[-2])
        current_ema = float(ema20.iloc[-1])

        direction = None

        if previous_close <= previous_ema and current_close > current_ema:
            direction = "up"

        elif previous_close >= previous_ema and current_close < current_ema:
            direction = "down"

        if direction:
            results.append({
                "name": name,
                "symbol": symbol,
                "direction": direction,
                "price": round(current_close, 4)
            })

            print(f"CROSS {direction.upper()}!")

    except Exception as error:
        print(f"Errore {name}: {error}")

output = {
    "updated": datetime.now(timezone.utc).isoformat(),
    "total": len(results),
    "commodities": results
}

with open("commodities.json", "w", encoding="utf-8") as file:
    json.dump(output, file, indent=2, ensure_ascii=False)

print(f"\nCompletato: {len(results)} cross trovati.")
