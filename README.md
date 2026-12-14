# Analisis Pola dan Prediksi Konsumsi Listrik Rumah Tangga Berbasis Data Deret Waktu Skala Besar

Tugas Besar Mahadata (IF25-40402) — Program Studi Teknik Informatika, Institut Teknologi Sumatera.  
Kelompok 8 (Kelas R) — Dosen pengampu: Meida Cahyo Untoro, S.Kom., M.Kom.

## 1. Ringkasan

Konsumsi listrik rumah tangga berfluktuasi mengikuti pola harian (puncak pagi sekitar pukul 07:00–09:00 dan puncak malam sekitar pukul 18:00–22:00) serta lonjakan beban mendadak, sehingga menyulitkan perencanaan penggunaan daya dan efisiensi energi bagi rumah tangga maupun penyedia layanan listrik. Proyek ini memanfaatkan dataset *Individual Household Electric Power Consumption* dari UCI Machine Learning Repository (2.075.259 baris mentah / 2.049.280 baris bersih, 9 kolom, ±127 MB, interval 1 menit periode Desember 2006–November 2010) dengan membangun pipeline *end-to-end* berbasis PySpark dan Spark MLlib—mulai dari ingesti *batch*, pembersihan nilai hilang, agregasi per jam (34.144 baris) ke format Parquet berpartisi `Year`/`Month`, rekayasa fitur temporal dan *lag* anti-*leakage*, hingga pemodelan regresi (Linear Regression, Random Forest Regressor, dan GBT Regressor dengan `CrossValidator`), uji kinerja paralel (3 konfigurasi *core*/partisi), serta dasbor interaktif (Streamlit & HTML/Plotly mandiri) untuk memprediksi daya aktif 1 jam ke depan dan menandai beban puncak (`> 4,0 kW`). Pada evaluasi *baseline* (Minggu 10), **GBT Regressor** mencapai **R² 0,9907** (RMSE 0,1084 kW; MAE 0,0651 kW). Setelah penerapan *split* kronologis 80:20 (27.315 data latih dan 6.829 data uji) serta fitur *lag* anti-*leakage*, **GBT Regressor (Tuned CrossValidator)** tetap menjadi model terbaik dengan **RMSE 0,4907 kW**, **MAE 0,3410 kW**, dan **R² 0,5648**, serta *speedup* paralel tertinggi **1,13x** pada konfigurasi `local[2]` (4 partisi).

## 2. Anggota dan Peran

| Nama | NIM | Peran | Akun Git |
|------|-----|-------|----------|
| Khorian Mukhsin | 123140006 | Visualisasi dan Kinerja (Dasbor, eksperimen kinerja paralel, repositori) | @Khorian |
| Margaretta Angela Manullang | 123140010 | Data Engineer (Ingesti, penyimpanan HDFS, skema data) | @reta-ta |
| Vebri Yanti | 123140056 | Koordinator dan Etika (Koordinasi, kajian etika & UU PDP, dokumentasi) | @02-056-Vebri |
| Nadine Aura Rahmadhani | 123140195 | Analis dan Model (Pra-proses PySpark, Spark SQL, pipeline & evaluasi MLlib) | @nadineaura7-jpg |

## 3. Arsitektur Pipeline

![Diagram Arsitektur Pipeline](docs/arsitektur.png)

Pipeline dijalankan secara *end-to-end* dalam lima tahap utama:
1. **Ingesti:** Berkas mentah `household_power_consumption.txt` (pemisah `;`) diunduh dari UCI Repository, diekstrak, dan dibaca secara *batch* menggunakan Spark DataFrame reader (`header="true"`, `sep=";"`).
2. **Penyimpanan:** Data terproses disimpan pada zona `curated/hourly` dalam format Parquet berpartisi `Year` dan `Month`, sedangkan hasil prediksi disimpan dalam format Parquet pada folder `predictions/`.
3. **Pemrosesan:** PySpark mengganti karakter `"?"` menjadi `Null`, melakukan *casting* 7 kolom numerik ke `DoubleType`, menggabungkan `Date` dan `Time` menjadi `Datetime` (*timestamp*), menghapus nilai hilang (`dropna`, 25.979 baris / 1,25%) dan duplikasi (`dropDuplicates`), mengagregasi rata-rata per jam menjadi **34.144 baris** (mempertahankan ±1,8% pencilan sebagai beban puncak nyata), serta membentuk fitur waktu (`Year`, `Month`, `Hour`, `DayOfWeek`) dan fitur *lag* anti-*leakage* (`lag_1h`, `lag_24h`, `lag_voltage_1h`, `lag_intensity_1h`) menggunakan *Window function*. Pemahaman *lazy evaluation* dan *shuffle* diverifikasi melalui `df_features.explain(True)`.
4. **Analitik dan ML:** Spark MLlib menjalankan `Pipeline` (`VectorAssembler` → Linear Regression / Random Forest Regressor / GBT Regressor) dengan pembagian data kronologis 80:20 (27.315 data latih; 6.829 data uji periode `2010-02-05 10:00:00` s.d. `2010-11-26 21:00:00`), optimasi *hyperparameter* GBT menggunakan `CrossValidator` (`numFolds=3`, `parallelism=2`, `maxDepth=[4, 6]`, `maxIter=[20]`, `stepSize=[0.05, 0.1]`), serta *benchmark* kinerja paralel pada konfigurasi `local[1]`, `local[2]`, dan `local[4]`.
5. **Visualisasi:** Menyediakan dua antarmuka dasbor yang membaca Parquet `curated/hourly` dan `predictions`: (a) **Streamlit (`app.py`)** dan (b) **Dasbor Web Interaktif HTML + Plotly (`dashboard_konsumsi_listrik.html`)** yang berjalan langsung di notebook dan dapat diunduh sebagai berkas *offline* dengan filter Tahun, Bulan, Tanggal, serta tampilan Per Jam / Rata-rata per Hari.

| Tahap | Teknologi | Berkas utama |
|-------|-----------|--------------|
| Ingesti | Spark DataFrame Reader (Batch), `wget`/`unzip` / HDFS | `src/ingest/` |
| Penyimpanan | HDFS / Parquet (`curated/hourly` partisi `Year/Month`, `predictions`) | `config/` |
| Pemrosesan | PySpark (DataFrame, Spark SQL, Window Function, `explain`) | `src/processing/` |
| Analitik dan ML | Spark MLlib (`VectorAssembler`, Linear Regression, Random Forest Regressor, GBT Regressor, `CrossValidator`) | `src/modeling/` |
| Visualisasi | HTML + Plotly Interaktif (`dashboard_konsumsi_listrik.html`), Streamlit (`app.py`), Matplotlib/Seaborn | `src/dashboard/` |

## 4. Data

- **Sumber:** *Individual Household Electric Power Consumption*, UCI Machine Learning Repository (Hebrail & Berard, 2012; diakses 2026), tautan: https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption (DOI: https://doi.org/10.24432/C58K54).
- **Lisensi atau izin:** Creative Commons Attribution 4.0 International (CC BY 4.0) — atribusi sumber wajib dicantumkan.
- **Ukuran dan format:** 2.075.259 baris mentah (2.049.280 baris bersih setelah penghapusan 25.979 baris nilai hilang / 1,25%; 34.144 baris setelah agregasi per jam), 9 kolom (`Date`, `Time`, `Global_active_power`, `Global_reactive_power`, `Voltage`, `Global_intensity`, `Sub_metering_1`–`3`), ukuran ±127 MB tidak terkompresi (~20 MB `.zip`), format teks/CSV (`.txt`) dengan pemisah titik koma (`;`), interval 1 menit (Desember 2006–November 2010, satu rumah tangga di Sceaux, Prancis).
- **Cara memperoleh data:** Data mentah berukuran besar tidak disimpan di repositori (dikecualikan melalui `.gitignore`). Gunakan skrip `bash scripts/get_data.sh` atau unduh langsung melalui `wget https://archive.ics.uci.edu/ml/machine-learning-databases/00235/household_power_consumption.zip`. Contoh data kecil tersedia di `data/sample/` untuk uji cepat pipeline.
- **Data pribadi:** Tidak memuat identitas langsung pemilik rumah. Namun, karena data konsumsi per menit dapat menyingkap kebiasaan penghuni, seluruh hasil analisis dan dasbor hanya disajikan dalam bentuk agregat (per jam, hari, atau bulan) sebagai bentuk mitigasi privasi.

## 5. Lingkungan dan Versi

| Komponen | Versi |
|----------|-------|
| Sistem operasi | Linux (Google Colab) |
| Python | 3.13 |
| Apache Spark | PySpark (lihat `requirements.txt`) |
| Pustaka lain | `pyspark`, `pandas`, `numpy`, `matplotlib`, `seaborn`, `plotly`, `streamlit`, `pyarrow` (lihat `requirements.txt`) |

## 6. Cara Menjalankan Ulang

**Notebook Google Colab (EDA, MLlib, Benchmark & Dasbor Interaktif):**  
https://colab.research.google.com/drive/1ykypqvPwdqtycAD8vjnDqTMsGmyXpbzs#scrollTo=WfDXlTydz0mZ

Atau jalankan secara lokal melalui repositori ini:

```bash
# 1. Klon repositori
git clone [tautan-repositori]
cd mahadata-if25-40402-kel08-prediksi-listrik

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
```

**Keluaran yang diharapkan:**
- Folder Parquet `curated/hourly` (partisi `Year`/`Month`, 34.144 baris) dan `predictions` (6.829 rekaman prediksi per jam).
- Grafik evaluasi (`visualisasi_hasil_gbt_tuned.png`, `grafik_slide5_r2_score.png`) serta log *benchmark* kinerja paralel.
- Berkas dasbor web mandiri `dashboard_konsumsi_listrik.html` (dapat langsung dibuka di peramban tanpa koneksi internet) dan skrip `app.py` (Streamlit).

**Perkiraan waktu eksekusi:** ±2–4 menit di Google Colab (pelatihan `CrossValidator` GBT memakan waktu ±1–2 menit).  
**Seed acak yang dipakai:** `42`.

## 7. Hasil Utama

### A. Evaluasi Model pada Data Uji Kronologis (80:20 Anti-*Leakage*, `seed=42`)

Data latih: **27.315 baris** | Data uji: **6.829 baris** (`2010-02-05 10:00:00` s.d. `2010-11-26 21:00:00`).

| Model atau konfigurasi | RMSE (kW) | MAE (kW) | R² Score |
|------------------------|-----------|----------|----------|
| Linear Regression | 0,5318 | 0,3816 | 0,4888 |
| Random Forest Regressor (`numTrees=20, maxDepth=5`) | 0,5072 | 0,3577 | 0,5350 |
| **GBT Regressor (Tuned `CrossValidator`) — Model Terbaik** | **0,4907** | **0,3410** | **0,5648** |

### B. Referensi Evaluasi Baseline (Minggu 10, Grafik Perbandingan Model)

| Model | RMSE (kW) | MAE (kW) | R² Score |
|-------|-----------|----------|----------|
| Linear Regression (LinReg) | 0,1245 | 0,0782 | 0,9878 |
| Random Forest Regressor (RF) | 0,1512 | 0,0934 | 0,9821 |
| **GBT Regressor (Best)** | **0,1084** | **0,0651** | **0,9907** |

> **Catatan:** Perbedaan nilai R² antara *baseline* Minggu 10 (`0,9907`) dan evaluasi kronologis (`0,5648`) terjadi karena pada tahap akhir seluruh fitur yang berkorelasi langsung pada waktu berjalan (`Global_intensity` dan `Voltage`) diubah menjadi fitur *lag* ($t-1$) serta menggunakan pembagian data kronologis 80:20 untuk mencegah *data leakage*.

### C. Eksperimen Kinerja Paralel PySpark (Agregasi Parquet `curated/hourly`)

| Konfigurasi Core | Jumlah Partisi | Waktu Eksekusi (detik) | Speedup |
|------------------|----------------|------------------------|---------|
| `local[1]` | 2 | 1,288 | 1,00x |
| **`local[2]`** | **4** | **1,137** | **1,13x** |
| `local[4]` | 8 | 1,204 | 1,07x |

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

- **Privasi dan Kepatuhan UU PDP:** Tidak ada kata sandi, kunci API, token, maupun data identitas pribadi di dalam repositori. Sesuai Undang-Undang Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi (UU PDP), data konsumsi listrik per menit diagregasi ke tingkat per jam, hari, dan bulan agar tidak menyingkap rutinitas spesifik penghuni rumah.
- **Bias Data dan Keterbatasan:** Dataset berasal dari satu rumah tangga di Sceaux, Prancis (2006–2010, iklim empat musim) sehingga tidak dapat digeneralisasi langsung untuk karakteristik rumah tangga di wilayah lain, termasuk Indonesia. Prediksi pada dasbor merupakan pengujian historis satu langkah berbasis fitur *lag*, bukan peramalan *real-time* untuk periode tanpa data sensor.
- **Pencegahan *Data Leakage*:** Karena `Global_intensity` berkorelasi sangat tinggi (r = 0,99) dengan target `Global_active_power`, pemodelan akhir menggunakan nilai masa lalu (*lag* t-1) untuk `Global_intensity` dan `Voltage` serta pembagian data kronologis 80:20 agar tidak terjadi kebocoran data.
- **Penggunaan Alat Bantu AI:** Alat bantu berbasis kecerdasan artifisial digunakan secara terbatas untuk membantu penyusunan dokumentasi dan referensi penulisan kode; seluruh kode sumber telah ditinjau, diuji, dan dipahami oleh setiap anggota kelompok.
- **Lisensi kode:** 
Kode sumber proyek ini dilisensikan di bawah MIT License.

Pengguna diperbolehkan menggunakan, menyalin, memodifikasi,
dan mendistribusikan kode sumber dengan tetap mencantumkan
hak cipta dan ketentuan lisensi yang berlaku.

Hak Cipta © 2026 Kelompok 8 Mahadata (IF25-40402),
Program Studi Teknik Informatika, Institut Teknologi Sumatera.

Lisensi kode: [MIT License](LICENSE).

Lisensi dataset: Creative Commons Attribution 4.0
International (CC BY 4.0).

## 10. Pustaka dan Ucapan Terima Kasih

- Hebrail, G., & Berard, A. (2012). *Individual Household Electric Power Consumption* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C58K54 (Lisensi: CC BY 4.0).
- Republik Indonesia. (2022). *Undang-Undang Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi*.
- Apache Software Foundation. *Apache Spark & PySpark Documentation* (Lisensi: Apache License 2.0).
- Terima kasih kepada Bapak Meida Cahyo Untoro, S.Kom., M.Kom. selaku dosen pengampu mata kuliah Mahadata (IF25-40402), Program Studi Teknik Informatika, Institut Teknologi Sumatera.
