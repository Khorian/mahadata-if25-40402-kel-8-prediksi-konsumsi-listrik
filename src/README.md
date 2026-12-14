# Kode sumber

Kode diekstrak dari notebook Dashboard Final. Tahap ingest, clean, features, train, plot, dan benchmark memakai variabel Spark yang sama, sehingga tidak dijalankan satu per satu sebagai proses Python terpisah. Jalankan melalui `bash scripts/run_pipeline.sh`.

- `ingest/`: membaca dataset.
- `processing/`: pembersihan, agregasi dan fitur lag.
- `modeling/`: pelatihan model, evaluasi, grafik, benchmark.
- `dashboard/`: aplikasi Streamlit dan pembuat HTML versi sederhana final (filter, kartu ringkasan, indikator beban puncak, dan grafik aktual vs prediksi).

Setelah hasil Parquet tersedia, jalankan `streamlit run src/dashboard/app.py` dari root untuk membuka Streamlit, atau `python src/dashboard/build_dashboard.py` untuk menghasilkan HTML mandiri.
