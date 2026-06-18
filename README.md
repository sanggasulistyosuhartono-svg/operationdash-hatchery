# OperationDash Hatchery

Dashboard interaktif berbasis upload Excel untuk analisa Financial & Operation Hatchery.

## Modul Awal
- Upload Excel
- Pilih sheet
- Mapping kolom
- Filter Unit / Tahun / Bulan
- KPI Budget vs Actual
- Financial Performance
- Cost Analysis
- Biaya Rp/Ekor
- Simulasi GM & BEP
- Export data terfilter

## Deploy Online
Aplikasi ini siap dideploy ke Streamlit Community Cloud.

Entry point:

```bash
app.py
```

Dependencies:

```bash
requirements.txt
```

## Rumus Utama

Biaya Rp/Ekor = Total Biaya / Sales Volume Ekor

Revenue = ASP × Sales Volume

Gross Profit = Revenue - Total Cost

GM % = Gross Profit / Revenue

BEP Sales Volume = Fixed Cost / (ASP - Variable Cost per Ekor)
