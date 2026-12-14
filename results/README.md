# Hasil pengujian

- `bukti_pengujian_colab.pdf`: PDF hasil eksekusi yang diserahkan kelompok.
- `ringkasan_pengujian.md`: ringkasan hasil dan sumber.
- `benchmark_notebook.txt`, `benchmark.csv`: output benchmark terbaru dari notebook final.
- `benchmark_notebook_lama.txt`: output sebelumnya untuk riwayat.
- `output_model_notebook.txt`, `evaluasi_model.csv`: output model kronologis dan tabel ringkas dari notebook final.
- `output_dashboard_notebook.txt`: output persiapan dan pembuatan dashboard final.
- Lima PNG: grafik asli yang diekstrak dari output notebook final.
- `dashboard_konsumsi_listrik.html`: dashboard HTML offline yang diekstrak dari `iframe` output notebook final. Buka langsung di browser; berisi 6.829 prediksi historis dan Plotly. Tidak diperlukan pelatihan ulang untuk melihat demo ini.

R² pada kartu dashboard adalah referensi grafik 0,9907. R² hasil evaluasi kronologis 0,5648; RMSE 0,4907 kW; MAE 0,3410 kW. Ketiganya juga cocok dengan perhitungan ulang dari data prediksi yang tertanam pada HTML.
