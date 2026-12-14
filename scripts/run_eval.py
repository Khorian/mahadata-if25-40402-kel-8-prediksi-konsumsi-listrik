"""Re-evaluate the saved GBT predictions (not the reference chart)."""
from pathlib import Path
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parents[1]
path = root / "predictions"
if not path.exists():
    raise FileNotFoundError("Jalankan bash scripts/run_pipeline.sh terlebih dahulu.")
df = pd.read_parquet(path, columns=["Global_active_power", "prediction"])
df = df.replace([np.inf, -np.inf], np.nan).dropna()
if df.empty:
    raise ValueError("Prediksi kosong.")
y = df["Global_active_power"].to_numpy()
pred = df["prediction"].to_numpy()
err = y - pred
sst = ((y - y.mean()) ** 2).sum()
r2 = 1 - (err ** 2).sum() / sst if sst > 0 else np.nan
rmse = np.sqrt((err ** 2).mean())
mae = np.abs(err).mean()
print(f"GBT Tuned: RMSE={rmse:.4f} kW | MAE={mae:.4f} kW | R2={r2:.4f}")
pd.DataFrame([{"model": "GBT Tuned", "rmse_kw": rmse, "mae_kw": mae, "r2": r2, "n": len(df)}]).to_csv(root / "results" / "evaluation_run.csv", index=False)
