# Ringkasan hasil pengujian Colab

Sumber: notebook final Kelompok 8 (22 sel) dan [PDF bukti pengujian Colab](bukti_pengujian_colab.pdf), 26 halaman.

| Indikator | Hasil | Halaman PDF |
|---|---:|---:|
| Data mentah | 2.075.259 baris, 9 kolom | 1 |
| Data bersih | 2.049.280 baris | 2 |
| Missing value | 25.979 baris | 2 |
| Data per jam siap model (setelah pembentukan lag) | 34.144 baris | 6 |
| Rekaman prediksi | 6.829 | 11 |
| Awal periode data uji | 2010-02-05 10:00:00 | 11 |
| Akhir periode data uji | 2010-11-26 21:00:00 | 11 |
| R² GBT hasil evaluasi ulang file prediksi | 0,5648 | 11 |

## Benchmark terbaru (halaman 8)

| Core | Partisi | Waktu (detik) | Speedup |
|---|---:|---:|---:|
| local[1] | 2 | 1,288 | 1,00x |
| local[2] | 4 | 1,137 | 1,13x |
| local[4] | 8 | 1,204 | 1,07x |

Konfigurasi tercepat adalah local[2] dengan empat partisi. Waktu benchmark dapat berubah antar-eksekusi. Log terbaru: `benchmark_notebook.txt`; log sebelumnya: `benchmark_notebook_lama.txt`.

## Evaluasi model

Halaman 9–10 menampilkan nilai R² referensi yang ditulis langsung ke kode grafik: Linear Regression 0,9878; RF 0,9821; GBT 0,9907. Nilai ini bukan evaluasi ulang kronologis.

Log `output_model_notebook.txt` telah diganti dengan output notebook final, yang memuat evaluasi ketiga model. GBT Tuned RMSE 0,4907 kW, MAE 0,3410 kW, R² 0,5648. Nilai ini juga dikonfirmasi dengan menghitung ulang 6.829 pasang aktual/prediksi dari output dashboard final.

## Dashboard

Kode dashboard sederhana ada pada halaman 12–25. Halaman 26 memperlihatkan bagian atas dashboard yang dirender dan peringatan IPython tentang penggunaan IFrame. Cetakan PDF tidak memperlihatkan seluruh grafik atau membuktikan semua interaksi telah diuji. Dashboard menampilkan prediksi historis, bukan prakiraan periode tanpa data sensor.

Notebook final sudah disertakan di `notebooks/`, dengan output dibersihkan. Dashboard HTML dari output notebook juga disertakan secara terpisah. Ringkasan ini mendokumentasikan bukti eksekusi yang diberikan kelompok, bukan pelatihan pipeline Spark baru.
