# Data

Dataset: Individual Household Electric Power Consumption (Hebrail & Berard, 2012), UCI Machine Learning Repository.

- Sumber: https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption
- DOI: https://doi.org/10.24432/C58K54
- Lisensi dataset: CC BY 4.0
- Resolusi: 1 menit, Desember 2006–November 2010; satu rumah tangga di Prancis.
- Format: TXT dipisahkan titik koma (`;`), 2.075.259 baris, 9 kolom.

| Kolom | Keterangan |
|---|---|
| Date | Tanggal |
| Time | Waktu |
| Global_active_power | Daya aktif global (kW), target regresi |
| Global_reactive_power | Daya reaktif global (kW) |
| Voltage | Tegangan (V) |
| Global_intensity | Arus (A) |
| Sub_metering_1 | Energi submeter dapur (Wh) |
| Sub_metering_2 | Energi submeter laundry (Wh) |
| Sub_metering_3 | Energi submeter pemanas air dan AC (Wh) |

Data mentah tidak disertakan dalam ZIP. Jalankan `bash scripts/get_data.sh` dari root repositori. Folder `sample/` berisi lima rekaman asli yang diekstrak dari output `df_raw.show(5)` pada notebook final. Sampel hanya untuk pengecekan skema dan ingesti, bukan pelatihan model.
