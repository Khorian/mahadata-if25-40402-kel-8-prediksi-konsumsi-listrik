"""Run source cells sequentially in a shared namespace, like the notebook."""
from pathlib import Path
import os
import shutil

root = Path(__file__).resolve().parents[1]
os.chdir(root)
if not (root / "household_power_consumption.txt").is_file():
    raise FileNotFoundError("Jalankan bash scripts/get_data.sh terlebih dahulu.")
(root / "results").mkdir(exist_ok=True)

stages = [
    "src/ingest/ingest.py",
    "src/processing/clean.py",
    "src/processing/features.py",
    "src/modeling/train.py",
    "src/modeling/plot_results.py",
    "src/modeling/benchmark.py",
    "src/dashboard/build_dashboard.py",
]
namespace = {"__name__": "__main__"}
try:
    for stage in stages:
        path = root / stage
        print(f"\n=== {stage} ===", flush=True)
        namespace["__file__"] = str(path)
        exec(compile(path.read_text(encoding="utf-8"), str(path), "exec"), namespace)
finally:
    for key in ("spark", "spark_bench"):
        session = namespace.get(key)
        if session is not None:
            try:
                session.stop()
            except Exception:
                pass
for name in ("visualisasi_hasil_gbt_tuned.png", "grafik_slide5_r2_score.png"):
    if (root / name).exists():
        shutil.copy2(root / name, root / "results" / name)
