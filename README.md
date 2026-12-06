# Analisis Pola dan Prediksi Konsumsi Listrik Rumah Tangga Berbasis Data Deret Waktu Skala Besar

Tugas Besar Mahadata (IF25-40402) — Program Studi Teknik Informatika, Institut Teknologi Sumatera.  
Kelompok 8 (Kelas R) — Dosen pengampu: Meida Cahyo Untoro, S.Kom., M.Kom.

- **Repositori GitHub:** [https://github.com/Khorian/mahadata-if25-40402-kel-8-prediksi-konsumsi-listrik](https://github.com/Khorian/mahadata-if25-40402-kel-8-prediksi-konsumsi-listrik)
- **Notebook Google Colab (EDA, MLlib, Benchmark & Dasbor):** [https://colab.research.google.com/drive/1kCOoIMZ7Y54cy1ZvzZES1BOH-KapJRbl?usp=sharing](https://colab.research.google.com/drive/1kCOoIMZ7Y54cy1ZvzZES1BOH-KapJRbl?usp=sharing)

## 1. Ringkasan

Konsumsi listrik rumah tangga berfluktuasi secara dinamis mengikuti pola harian (puncak pagi pukul 07.00–09.00 sekitar ~1,5 kW dan puncak malam pukul 18.00–22.00 sekitar ~1,9 kW) serta lonjakan beban mendadak di atas 4,0 kW (maksimum 11,122 kW), sehingga menyulitkan perencanaan pengelolaan beban dan penghematan energi oleh pengguna maupun penyedia layanan listrik. Proyek ini memanfaatkan dataset deret waktu skala besar *Individual Household Electric Power Consumption* dari UCI Machine Learning Repository (2.075.259 baris mentah; 2.049.280 baris bersih; 34.144 baris hasil agregasi per jam siap model, ±126,8 MB) dengan membangun pipeline *end-to-end* berbasis Apache Spark. Pipeline mencakup ingesti *batch* ke HDFS, penyimpanan Parquet terpartisi `Year`/`Month`, pembersihan dan agregasi per jam dengan PySpark (DataFrame, Spark SQL, Window function), pemodelan regresi Spark MLlib (`LinearRegression`, `RandomForestRegressor`, `GBTRegressor` dengan `CrossValidator`), eksperimen kinerja paralel, serta dasbor keputusan berbasis **Streamlit** dan **Plotly** (`app.py`). Pada tahap prototipe baseline (Minggu 10), model terbaik **GBT Regressor** mencapai **RMSE 0,1084 kW**, **MAE 0,0651 kW**, dan **R² 0,9907** pada data uji, sedangkan eksperimen kinerja paralel mencapai *speedup* tertinggi **1,96x** pada konfigurasi `local[2]` (4 partisi).

## 2. Anggota dan Peran

| Nama | NIM | Peran |
|------|-----|-------|
| Khorian Mukhsin | 123140006 | Visualisasi dan Kinerja (Dasbor & Eksperimen Paralel) |
| Margaretta Angela Manullang | 123140010 | Data Engineer (Ingesti, HDFS, & Skema Data) |
| Nadine Aura Rahmadhani | 123140195 | Analis dan Model (PySpark & Pipeline MLlib) |
| Vebri Yanti | 123140056 | Koordinator dan Etika (Koordinasi, Etika UU PDP, & Dokumentasi) |

## 3. Arsitektur Pipeline

![Arsitektur Pipeline End-to-End](docs/arsitektur.png)

Pipeline dijalankan secara *end-to-end* dalam lima tahap utama:

1. **Ingesti:** Berkas mentah `household_power_consumption.txt` (pemisah `;`) diunduh sekali secara *batch*, diunggah ke HDFS zona `raw`, dan dibaca menggunakan Spark DataFrame reader (`header=true`, `sep=";"`).
2. **Penyimpanan:** HDFS dibagi menjadi zona `raw` (berkas `.txt` asli), zona `curated/hourly` (format kolom Parquet hasil agregasi per jam terpartisi berdasarkan `Year` dan `Month`), serta tabel hasil prediksi (`predictions`) berformat Parquet.
3. **Pemrosesan:** PySpark (DataFrame, Spark SQL, dan Window function) mengonversi karakter `?` menjadi `Null`, melakukan *casting* 7 kolom numerik ke `DoubleType`, menggabungkan `Date` dan `Time` menjadi `Datetime` (`Timestamp`), menjalankan `dropna` (menghapus 25.979 baris / 1,25% nilai hilang) dan `dropDuplicates`, melakukan agregasi rata-rata per jam menjadi **34.144 baris**, serta membentuk fitur waktu (`Hour`, `DayOfWeek`, `Month`) dan fitur *lag* anti-*leakage* (`lag_1h`, `lag_24h`, `lag_voltage_1h`, `lag_intensity_1h`).
4. **Analitik dan ML:** Spark MLlib Pipeline (`VectorAssembler` → `LinearRegression`, `RandomForestRegressor`, `GBTRegressor`) dengan pembagian data kronologis 80:20, penyetelan hyperparameter melalui `CrossValidator` (`maxDepth`: `[4, 6]`, `maxIter`: `[20]`, `stepSize`: `[0.05, 0.1]`, `numFolds=3`), serta evaluasi metrik RMSE, MAE, dan R².
5. **Visualisasi:** Dasbor interaktif **Streamlit + Plotly** (`app.py`) membaca hasil prediksi Parquet (`curated/hourly` dan `predictions`) untuk menampilkan ringkasan metrik evaluasi, peringatan & indikator beban puncak (> 4,0 kW), grafik aktual vs prediksi (7 hari terakhir / 168 jam), serta pola rata-rata konsumsi listrik berdasarkan jam (`Hour`).

| Tahap | Teknologi | Berkas utama |
|-------|-----------|--------------|
| Ingesti | Spark DataFrame Reader (batch), HDFS (`hdfs dfs -put`) | `src/ingest/` |
| Penyimpanan | HDFS (zona `raw` `.txt`, zona `curated/hourly` Parquet partisi `Year`/`Month`) | `config/` |
| Pemrosesan | PySpark (DataFrame, Spark SQL, Window Function) | `src/processing/` |
| Analitik dan ML | Spark MLlib (`VectorAssembler`, Linear Regression, Random Forest, GBT Regressor, `CrossValidator`) | `src/modeling/` |
| Visualisasi | Streamlit, Plotly, Matplotlib, Seaborn | `src/dashboard/app.py` |

## 4. Data

- **Sumber:** *Individual Household Electric Power Consumption*, UCI Machine Learning Repository (Hebrail & Berard, 2012), diakses tahun 2026 — [https://doi.org/10.24432/C58K54](https://doi.org/10.24432/C58K54) ([Halaman Dataset](https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption)).
- **Lisensi atau izin:** CC BY 4.0 (wajib mencantumkan atribusi sumber).
- **Ukuran dan format:** 2.075.259 baris mentah (2.049.280 baris bersih; 34.144 baris agregasi per jam), 9 kolom (`Date`, `Time`, `Global_active_power`, `Global_reactive_power`, `Voltage`, `Global_intensity`, `Sub_metering_1`–`3`), ukuran ±126,8 MB tidak terkompresi dalam format teks/CSV (`.txt`) berpemisah titik koma (`;`), interval 1 menit (Desember 2006 – November 2010) dari satu rumah tangga di Sceaux, Prancis.
- **Ringkasan statistik (data bersih):** `Global_active_power` rata-rata 1,0916 kW (min 0,076 kW, maks 11,122 kW); `Voltage` rata-rata 240,84 V; `Global_intensity` rata-rata 4,63 A. Konsumsi sub-metering didominasi oleh Pemanas Air & AC (`Sub_metering_3`, ~65%).
- **Cara memperoleh data:** Data mentah berukuran besar tidak disimpan di repositori ini. Unduh data melalui skrip `bash scripts/get_data.sh` atau ikuti panduan pada [`data/README.md`](data/README.md). Contoh data kecil untuk pengujian cepat tersedia pada folder `data/sample/`.
- **Data pribadi:** Tidak memuat identitas pemilik secara langsung, namun pola konsumsi per menit dapat menggambarkan kebiasaan penghuni rumah. Sebagai mitigasi privasi, seluruh hasil analisis dan tampilan dasbor hanya disajikan secara agregat (per jam, hari, atau bulan).

## 5. Lingkungan dan Versi

| Komponen | Versi |
|----------|-------|
| Sistem operasi | Ubuntu 22.04 LTS (Google Colab / Docker) / Windows 11 |
| Python | 3.10+ |
| Apache Spark | 3.5.x (PySpark) |
| Pustaka lain | lihat `requirements.txt` (`pyspark`, `pandas`, `matplotlib`, `seaborn`, `streamlit`, `plotly`) |

## 6. Cara Menjalankan Ulang

### A. Menjalankan melalui Repositori Lokal / Docker

```bash
# 1. Klon repositori
git clone [https://github.com/Khorian/mahadata-if25-40402-kel-8-prediksi-konsumsi-listrik.git](https://github.com/Khorian/mahadata-if25-40402-kel-8-prediksi-konsumsi-listrik.git)
cd mahadata-if25-40402-kel-8-prediksi-konsumsi-listrik

# 2. Siapkan lingkungan
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. Ambil atau siapkan data
bash scripts/get_data.sh

# 4. Jalankan pipeline
bash scripts/run_pipeline.sh

# 5. Jalankan evaluasi
bash scripts/run_eval.sh

# 6. Jalankan dasbor Streamlit
streamlit run src/dashboard/app.py
```

### B. Menjalankan Eksplorasi & Prototipe di Google Colab

Notebook EDA, pemodelan Spark MLlib, eksperimen kinerja paralel, dan pembuatan `app.py` dapat dijalankan langsung melalui tautan berikut:  
[Buka Notebook di Google Colab](https://colab.research.google.com/drive/1kCOoIMZ7Y54cy1ZvzZES1BOH-KapJRbl?usp=sharing)

**Keluaran yang diharapkan:**
- Berkas Parquet terkurasi pada `curated/hourly` (34.144 baris, terpartisi `Year`/`Month`).
- Tabel hasil prediksi pada `predictions` berformat Parquet.
- Ringkasan metrik evaluasi (RMSE, MAE, R²), grafik perbandingan aktual vs prediksi (`visualisasi_hasil_gbt_tuned.png`), dan dasbor interaktif Streamlit.

**Perkiraan waktu eksekusi:** ±1–2 menit untuk pelatihan `CrossValidator` GBTRegressor pada Google Colab; ±1–2 detik untuk agregasi benchmark Parquet.  
**Seed acak yang dipakai:** `42`.

## 7. Hasil Utama

### A. Evaluasi Model (Baseline Minggu 10 — Data Uji)

| Model atau konfigurasi | RMSE Uji (kW) | MAE Uji (kW) | R² Uji |
|------------------------|---------------|--------------|--------|
| Linear Regression (Baseline) | 0.1245 | 0.0782 | 0.9878 |
| Random Forest Regressor (`numTrees=20, maxDepth=5`) | 0.1512 | 0.0934 | 0.9821 |
| **GBT Regressor (`maxIter=20`, Model Terbaik)** | **0.1084** | **0.0651** | **0.9907** |

### B. Eksperimen Kinerja Paralel (Agregasi Parquet `curated/hourly`)

| Konfigurasi Core | Jumlah Partisi | Waktu Eksekusi (detik) | Speedup |
|------------------|----------------|------------------------|---------|
| `local[1]` | 2 | 2.043 | 1.00x |
| **`local[2]`** | **4** | **1.043** | **1.96x** |
| `local[4]` | 8 | 1.184 | 1.73x |

Hasil lengkap dan pembahasan: lihat laporan akhir (`docs/laporan-akhir.pdf`).

## 8. Struktur Repositori

```text
.
├── README.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── config/            # konfigurasi (tanpa kredensial)
├── data/
│   ├── README.md      # asal dan skema data
│   └── sample/        # contoh kecil untuk uji cepat
├── src/               # kode sumber
├── notebooks/         # eksplorasi (keluaran sel sudah dibersihkan)
├── scripts/           # skrip menjalankan ulang
├── tests/             # uji sederhana
├── results/           # tabel dan gambar hasil
└── docs/              # laporan, slide, diagram
```

## 9. Etika, Keamanan, dan Lisensi

- **Privasi dan Kepatuhan UU PDP:** Dataset tidak mencantumkan identitas pemilik, tetapi pola konsumsi listrik beresolusi 1 menit berpotensi menyingkap kebiasaan penghuni. Selaras dengan Undang-Undang Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi, seluruh keluaran analitik dan dasbor disajikan secara agregat (per jam, hari, atau bulan).
- **Bias Data dan Keterbatasan:** Data hanya berasal dari satu rumah tangga di Sceaux, Prancis (2006–2010, iklim empat musim), sehingga tidak dapat langsung digeneralisasi ke profil rumah tangga di wilayah lain termasuk Indonesia. Sebanyak 1,25% baris dengan nilai hilang dihapus, sedangkan pencilan ekstrem (±1,8%) dipertahankan karena merepresentasikan kejadian beban puncak nyata.
- **Pencegahan *Data Leakage*:** Karena `Global_intensity` berkorelasi sangat kuat (r = 0,99) dengan `Global_active_power`, pipeline final menggunakan fitur *lag* (`lag_1h`, `lag_24h`, `lag_voltage_1h`, `lag_intensity_1h`) dan pembagian data secara kronologis (80:20) agar evaluasi tidak terlalu optimistis.
- **Keamanan Repositori:** Tidak ada kata sandi, kunci API, token, maupun data pribadi di dalam repositori. Konfigurasi sensitif dikelola melalui variabel lingkungan dengan berkas contoh pada `config/`.
- **Penggunaan Alat Bantu AI:** Alat bantu berbasis kecerdasan artifisial digunakan secara terbatas untuk membantu penyusunan dokumentasi, *refactoring*, dan *debugging*; seluruh anggota kelompok memahami dan bertanggung jawab penuh atas setiap kode yang dikumpulkan.
- **Lisensi kode:** MIT License (lihat berkas `LICENSE`).

## 10. Pustaka dan Ucapan Terima Kasih

- Hebrail, G., & Berard, A. (2012). *Individual Household Electric Power Consumption* [Dataset]. UCI Machine Learning Repository. [https://doi.org/10.24432/C58K54](https://doi.org/10.24432/C58K54) (Lisensi: CC BY 4.0).
- Republik Indonesia. (2022). *Undang-Undang Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi*.
- Apache Spark & Apache Hadoop HDFS (Apache License 2.0).
- Terima kasih kepada Bapak Meida Cahyo Untoro, S.Kom., M.Kom. selaku dosen pengampu mata kuliah Mahadata (IF25-40402), Program Studi Teknik Informatika, Institut Teknologi Sumatera.
