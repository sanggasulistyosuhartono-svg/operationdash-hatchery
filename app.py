
import io
import math
from datetime import datetime

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


# ==========================================================
# OperationDash Hatchery
# Dashboard interaktif berbasis upload Excel
# ==========================================================

st.set_page_config(
    page_title="OperationDash Hatchery",
    page_icon="🦐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- CP Prima Style ----------
CP_GOLD = "#D1A726"
CP_NAVY = "#061A3A"
CP_NAVY_2 = "#001B3F"
CP_CREAM = "#FFF8EA"
CP_LIGHT_GOLD = "#EAD89F"
CP_GREEN = "#0A8F45"
CP_ORANGE = "#F28C00"
CP_RED = "#D71920"
WHITE = "#FFFFFF"

st.markdown(
    f"""
    <style>
        .stApp {{
            background: linear-gradient(180deg, {CP_CREAM} 0%, #ffffff 42%, #ffffff 100%);
        }}
        section[data-testid="stSidebar"] {{
            background: {CP_NAVY};
        }}
        section[data-testid="stSidebar"] * {{
            color: white;
        }}
        div[data-testid="stMetric"] {{
            background: white;
            border: 1px solid #eadfbe;
            padding: 18px 18px;
            border-radius: 18px;
            box-shadow: 0 4px 16px rgba(6,26,58,0.08);
        }}
        .main-title {{
            padding: 22px 26px;
            border-radius: 22px;
            background: linear-gradient(135deg, {CP_NAVY} 0%, {CP_NAVY_2} 70%);
            border-left: 9px solid {CP_GOLD};
            box-shadow: 0 8px 26px rgba(6,26,58,0.16);
            color: white;
            margin-bottom: 18px;
        }}
        .main-title h1 {{
            color: white;
            margin: 0;
            font-size: 34px;
            letter-spacing: 0.2px;
        }}
        .main-title p {{
            color: {CP_LIGHT_GOLD};
            margin: 8px 0 0 0;
            font-size: 16px;
        }}
        .section-card {{
            background: white;
            border: 1px solid #eadfbe;
            border-radius: 18px;
            padding: 18px;
            box-shadow: 0 4px 16px rgba(6,26,58,0.07);
            margin-bottom: 14px;
        }}
        .small-note {{
            color: #596579;
            font-size: 13px;
        }}
        .status-good {{
            color: {CP_GREEN};
            font-weight: 700;
        }}
        .status-bad {{
            color: {CP_RED};
            font-weight: 700;
        }}
        .status-warn {{
            color: {CP_ORANGE};
            font-weight: 700;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------- Utility Functions ----------
def clean_column_name(col):
    col = str(col).strip()
    col = col.replace("\n", " ")
    col = " ".join(col.split())
    return col


def to_numeric_series(s):
    if s is None:
        return None
    if pd.api.types.is_numeric_dtype(s):
        return s
    x = s.astype(str).str.strip()
    x = x.str.replace("Rp", "", regex=False)
    x = x.str.replace("%", "", regex=False)
    x = x.str.replace(".", "", regex=False)
    x = x.str.replace(",", ".", regex=False)
    x = x.str.replace(" ", "", regex=False)
    return pd.to_numeric(x, errors="coerce")


def normalize_month_value(value):
    if pd.isna(value):
        return np.nan

    month_map = {
        "jan": "Jan", "januari": "Jan", "january": "Jan", "1": "Jan", "01": "Jan",
        "feb": "Feb", "februari": "Feb", "february": "Feb", "2": "Feb", "02": "Feb",
        "mar": "Mar", "maret": "Mar", "march": "Mar", "3": "Mar", "03": "Mar",
        "apr": "Apr", "april": "Apr", "4": "Apr", "04": "Apr",
        "mei": "Mei", "may": "Mei", "5": "Mei", "05": "Mei",
        "jun": "Jun", "juni": "Jun", "june": "Jun", "6": "Jun", "06": "Jun",
        "jul": "Jul", "juli": "Jul", "july": "Jul", "7": "Jul", "07": "Jul",
        "agu": "Agu", "agustus": "Agu", "aug": "Agu", "august": "Agu", "8": "Agu", "08": "Agu",
        "sep": "Sep", "september": "Sep", "9": "Sep", "09": "Sep",
        "okt": "Okt", "oct": "Okt", "oktober": "Okt", "october": "Okt", "10": "Okt",
        "nov": "Nov", "november": "Nov", "11": "Nov",
        "des": "Des", "dec": "Des", "desember": "Des", "december": "Des", "12": "Des",
    }

    if isinstance(value, (pd.Timestamp, datetime)):
        return value.strftime("%b")

    text = str(value).strip().lower()
    text = text.replace(".0", "")
    return month_map.get(text, str(value))


def format_rp(value, suffix=""):
    if value is None or pd.isna(value):
        return "-"
    try:
        value = float(value)
    except Exception:
        return str(value)
    sign = "-" if value < 0 else ""
    value = abs(value)
    if value >= 1_000_000_000:
        return f"{sign}Rp {value/1_000_000_000:,.1f} M{suffix}".replace(",", "X").replace(".", ",").replace("X", ".")
    if value >= 1_000_000:
        return f"{sign}Rp {value/1_000_000:,.1f} Jt{suffix}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"{sign}Rp {value:,.0f}{suffix}".replace(",", ".")


def format_number(value, decimals=1):
    if value is None or pd.isna(value):
        return "-"
    try:
        return f"{float(value):,.{decimals}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except Exception:
        return str(value)


def smart_selectbox(label, options, preferred_keywords=None, index_none=True, key=None):
    options = list(options)
    display_options = ["- Tidak dipakai -"] + options if index_none else options

    default_idx = 0
    if preferred_keywords:
        lowered = [str(o).lower() for o in display_options]
        for kw in preferred_keywords:
            kw = kw.lower()
            for idx, val in enumerate(lowered):
                if kw in val:
                    default_idx = idx
                    break
            if default_idx != 0:
                break

    selected = st.selectbox(label, display_options, index=default_idx, key=key)
    if selected == "- Tidak dipakai -":
        return None
    return selected


def prepare_uploaded_excel(uploaded_file):
    xls = pd.ExcelFile(uploaded_file)
    return xls.sheet_names, xls


def filter_dataframe(df, unit_col=None, month_col=None, year_col=None):
    filtered = df.copy()

    with st.sidebar.expander("Filter Data", expanded=True):
        if unit_col and unit_col in filtered.columns:
            unit_values = sorted([x for x in filtered[unit_col].dropna().astype(str).unique()])
            selected_units = st.multiselect("Unit Hatchery", unit_values, default=unit_values)
            if selected_units:
                filtered = filtered[filtered[unit_col].astype(str).isin(selected_units)]

        if year_col and year_col in filtered.columns:
            year_values = sorted([x for x in filtered[year_col].dropna().astype(str).unique()])
            selected_years = st.multiselect("Tahun", year_values, default=year_values)
            if selected_years:
                filtered = filtered[filtered[year_col].astype(str).isin(selected_years)]

        if month_col and month_col in filtered.columns:
            month_order = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
            month_series = filtered[month_col].apply(normalize_month_value)
            month_values = [m for m in month_order if m in set(month_series.dropna())]
            other_months = sorted([m for m in month_series.dropna().unique() if m not in month_order])
            month_values = month_values + other_months
            selected_months = st.multiselect("Bulan", month_values, default=month_values)
            if selected_months:
                filtered = filtered[month_series.isin(selected_months)]

    return filtered


def show_data_quality(df):
    rows, cols = df.shape
    missing_cells = int(df.isna().sum().sum())
    duplicate_rows = int(df.duplicated().sum())

    c1, c2, c3 = st.columns(3)
    c1.metric("Jumlah Baris", f"{rows:,}".replace(",", "."))
    c2.metric("Jumlah Kolom", f"{cols:,}".replace(",", "."))
    c3.metric("Cell Kosong", f"{missing_cells:,}".replace(",", "."))

    if duplicate_rows > 0:
        st.info(f"Ditemukan {duplicate_rows} baris duplikat. Dashboard tetap berjalan, tetapi data sebaiknya dicek kembali.")


def chart_budget_vs_actual(df, group_col, budget_col, actual_col):
    plot_df = df.copy()
    plot_df[budget_col] = to_numeric_series(plot_df[budget_col])
    plot_df[actual_col] = to_numeric_series(plot_df[actual_col])

    if group_col:
        summary = plot_df.groupby(group_col, dropna=False)[[budget_col, actual_col]].sum().reset_index()
        x_col = group_col
    else:
        summary = pd.DataFrame({
            "Kategori": ["Total"],
            budget_col: [plot_df[budget_col].sum()],
            actual_col: [plot_df[actual_col].sum()],
        })
        x_col = "Kategori"

    long_df = summary.melt(id_vars=[x_col], value_vars=[budget_col, actual_col], var_name="Tipe", value_name="Nilai")
    fig = px.bar(
        long_df,
        x=x_col,
        y="Nilai",
        color="Tipe",
        barmode="group",
        text_auto=".2s",
        title="Budget vs Actual",
        color_discrete_sequence=[CP_LIGHT_GOLD, CP_GOLD],
    )
    fig.update_layout(
        height=430,
        plot_bgcolor="white",
        paper_bgcolor="white",
        title_font=dict(size=20, color=CP_NAVY),
        legend_title_text="",
        xaxis_title="",
        yaxis_title="Nilai",
    )
    st.plotly_chart(fig, use_container_width=True)


def chart_top_component(df, component_col, actual_col, top_n=10):
    plot_df = df.copy()
    plot_df[actual_col] = to_numeric_series(plot_df[actual_col])
    summary = (
        plot_df.groupby(component_col, dropna=False)[actual_col]
        .sum()
        .reset_index()
        .sort_values(actual_col, ascending=False)
        .head(top_n)
    )
    fig = px.bar(
        summary,
        x=actual_col,
        y=component_col,
        orientation="h",
        text_auto=".2s",
        title=f"Top {top_n} Komponen Actual",
        color_discrete_sequence=[CP_GOLD],
    )
    fig.update_layout(
        height=max(420, 45 * len(summary)),
        plot_bgcolor="white",
        paper_bgcolor="white",
        title_font=dict(size=20, color=CP_NAVY),
        xaxis_title="Actual",
        yaxis_title="Komponen",
        yaxis=dict(autorange="reversed"),
    )
    st.plotly_chart(fig, use_container_width=True)


def chart_trend(df, month_col, value_cols):
    month_order = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
    plot_df = df.copy()
    plot_df["_bulan_norm"] = plot_df[month_col].apply(normalize_month_value)

    numeric_cols = []
    for col in value_cols:
        if col and col in plot_df.columns:
            plot_df[col] = to_numeric_series(plot_df[col])
            numeric_cols.append(col)

    if not numeric_cols:
        return

    summary = plot_df.groupby("_bulan_norm", dropna=False)[numeric_cols].sum().reset_index()
    summary["_order"] = summary["_bulan_norm"].apply(lambda x: month_order.index(x) if x in month_order else 99)
    summary = summary.sort_values("_order").drop(columns="_order")

    long_df = summary.melt(id_vars=["_bulan_norm"], value_vars=numeric_cols, var_name="Metrik", value_name="Nilai")
    fig = px.line(
        long_df,
        x="_bulan_norm",
        y="Nilai",
        color="Metrik",
        markers=True,
        title="Trend Bulanan",
        color_discrete_sequence=[CP_GOLD, CP_NAVY, CP_GREEN, CP_ORANGE, CP_RED],
    )
    fig.update_layout(
        height=430,
        plot_bgcolor="white",
        paper_bgcolor="white",
        title_font=dict(size=20, color=CP_NAVY),
        xaxis_title="Bulan",
        yaxis_title="Nilai",
        legend_title_text="",
    )
    st.plotly_chart(fig, use_container_width=True)


def safe_div(a, b):
    try:
        if b == 0 or pd.isna(b):
            return np.nan
        return a / b
    except Exception:
        return np.nan


def make_download_excel(df):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Filtered Data")
    output.seek(0)
    return output


# ---------- Header ----------
st.markdown(
    """
    <div class="main-title">
        <h1>🦐 OperationDash Hatchery</h1>
        <p>Dashboard Financial & Operation Hatchery berbasis upload Excel</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------- Sidebar Upload ----------
st.sidebar.markdown("## Upload Data")
uploaded_file = st.sidebar.file_uploader(
    "Upload file Excel",
    type=["xlsx", "xls", "xlsm"],
    help="Upload file Excel seperti Budget vs Actual GM, Analisa Cost, atau Database Sales.",
)

st.sidebar.markdown("---")
st.sidebar.markdown("### Warna Template")
st.sidebar.markdown(
    f"""
    <div style="background:{CP_GOLD};height:14px;border-radius:8px;margin-bottom:8px;"></div>
    <div style="background:white;color:{CP_NAVY};padding:8px;border-radius:10px;font-size:12px;">
    CP Prima Theme<br>
    Gold • Navy • Cream
    </div>
    """,
    unsafe_allow_html=True,
)

if not uploaded_file:
    st.markdown(
        """
        <div class="section-card">
            <h3>Mulai dari upload Excel</h3>
            <p>Dashboard ini membaca file Excel secara otomatis. Setelah file diupload, Bapak bisa pilih sheet dan mapping kolom sesuai struktur data.</p>
            <p class="small-note">Versi MVP ini cocok untuk file Financial Performance, Budget vs Actual GM, Cost Response, COGM, dan data produksi.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Struktur data yang paling ideal")
    st.dataframe(
        pd.DataFrame(
            {
                "Tahun": [2026, 2026, 2026],
                "Bulan": ["Jan", "Feb", "Mar"],
                "Unit": ["Makassar", "Makassar", "Rembang"],
                "Kategori": ["COGM", "COGM", "Cost Response"],
                "Komponen": ["Packing", "Manufacturing Supply", "Electricity"],
                "Budget": [10000000, 12000000, 9000000],
                "Actual": [11500000, 11000000, 12500000],
                "Sales Volume": [27000000, 25000000, 23000000],
                "ASP": [60, 60, 60],
            }
        ),
        use_container_width=True,
    )
    st.stop()

try:
    sheet_names, xls = prepare_uploaded_excel(uploaded_file)
except Exception as e:
    st.error(f"File tidak bisa dibaca. Pastikan format Excel valid. Detail error: {e}")
    st.stop()

selected_sheet = st.sidebar.selectbox("Pilih Sheet", sheet_names)
header_row = st.sidebar.number_input(
    "Baris header ke-",
    min_value=1,
    max_value=30,
    value=1,
    step=1,
    help="Jika nama kolom belum terbaca benar, ubah angka ini. Contoh: header di baris 3 berarti isi 3.",
)

try:
    df = pd.read_excel(xls, sheet_name=selected_sheet, header=int(header_row) - 1)
except Exception as e:
    st.error(f"Sheet tidak bisa dibaca. Detail error: {e}")
    st.stop()

df.columns = [clean_column_name(c) for c in df.columns]
df = df.dropna(how="all").reset_index(drop=True)
df = df.loc[:, ~pd.Series(df.columns).astype(str).str.startswith("Unnamed").values]

if df.empty:
    st.warning("Sheet terbaca kosong. Coba ubah pilihan sheet atau baris header.")
    st.stop()

columns = list(df.columns)

# ---------- Column Mapping ----------
st.sidebar.markdown("---")
st.sidebar.markdown("## Mapping Kolom")

unit_col = smart_selectbox("Kolom Unit", columns, ["unit", "hatchery", "area"], key="unit_col")
year_col = smart_selectbox("Kolom Tahun", columns, ["tahun", "year"], key="year_col")
month_col = smart_selectbox("Kolom Bulan/Tanggal", columns, ["bulan", "month", "periode", "date", "tanggal"], key="month_col")
category_col = smart_selectbox("Kolom Kategori", columns, ["kategori", "category", "group", "jenis"], key="category_col")
component_col = smart_selectbox("Kolom Komponen", columns, ["komponen", "component", "cost", "description", "item"], key="component_col")
budget_col = smart_selectbox("Kolom Budget", columns, ["budget", "bgt", "plan"], key="budget_col")
actual_col = smart_selectbox("Kolom Actual", columns, ["actual", "act", "realisasi", "amount"], key="actual_col")
sv_col = smart_selectbox("Kolom Sales Volume", columns, ["sales volume", "volume", "sv", "nett", "net"], key="sv_col")
asp_col = smart_selectbox("Kolom ASP / Unit Price", columns, ["asp", "unit price", "up", "price"], key="asp_col")
cogm_col = smart_selectbox("Kolom COGM / Cost", columns, ["cogm", "cogs", "unit cost", "uc", "cost"], key="cogm_col")
gp_col = smart_selectbox("Kolom Gross Profit", columns, ["gross profit", "gp"], key="gp_col")
gm_col = smart_selectbox("Kolom Gross Margin %", columns, ["gross margin", "gm"], key="gm_col")

filtered_df = filter_dataframe(df, unit_col, month_col, year_col)

# ---------- Tabs ----------
tab_overview, tab_financial, tab_cost, tab_simulation, tab_data = st.tabs(
    ["Overview", "Financial Performance", "Cost Analysis", "Simulasi GM & BEP", "Data"]
)

with tab_overview:
    st.markdown("### Ringkasan Data")
    show_data_quality(filtered_df)

    st.markdown("### Preview Data")
    st.dataframe(filtered_df.head(200), use_container_width=True)

    if budget_col and actual_col:
        b = to_numeric_series(filtered_df[budget_col]).sum()
        a = to_numeric_series(filtered_df[actual_col]).sum()
        diff = a - b
        diff_pct = safe_div(diff, b) * 100

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Budget", format_rp(b))
        c2.metric("Total Actual", format_rp(a))
        c3.metric("Selisih", format_rp(diff), delta=f"{format_number(diff_pct, 1)}%")
        c4.metric("Achievement", f"{format_number(safe_div(a, b) * 100, 1)}%")

    st.markdown("### Grafik Cepat")
    if budget_col and actual_col:
        group_candidate = month_col or category_col or component_col
        chart_budget_vs_actual(filtered_df, group_candidate, budget_col, actual_col)
    elif actual_col and component_col:
        chart_top_component(filtered_df, component_col, actual_col)
    else:
        st.info("Mapping kolom Budget/Actual atau Actual/Komponen untuk menampilkan grafik otomatis.")

with tab_financial:
    st.markdown("### Financial Performance")
    metric_cols = [sv_col, asp_col, cogm_col, gp_col, gm_col]
    available_metric_cols = [c for c in metric_cols if c and c in filtered_df.columns]

    if available_metric_cols:
        numeric_df = filtered_df.copy()
        for col in available_metric_cols:
            numeric_df[col] = to_numeric_series(numeric_df[col])

        kpi_cols = st.columns(min(5, len(available_metric_cols)))
        for i, col in enumerate(available_metric_cols):
            val = numeric_df[col].mean() if "margin" in col.lower() or col == gm_col else numeric_df[col].sum()
            if col == gm_col:
                kpi_cols[i % len(kpi_cols)].metric(col, f"{format_number(val, 1)}%")
            elif col == asp_col or col == cogm_col:
                kpi_cols[i % len(kpi_cols)].metric(col, f"Rp {format_number(val, 1)}/ekor")
            else:
                kpi_cols[i % len(kpi_cols)].metric(col, format_number(val, 1))

        if month_col:
            chart_trend(filtered_df, month_col, available_metric_cols)
        elif budget_col and actual_col:
            chart_budget_vs_actual(filtered_df, category_col or component_col, budget_col, actual_col)
    else:
        st.info("Mapping kolom Sales Volume, ASP, COGM, Gross Profit, atau Gross Margin untuk menampilkan financial performance.")

    if budget_col and actual_col:
        st.markdown("### Budget vs Actual")
        chart_budget_vs_actual(filtered_df, month_col or category_col or component_col, budget_col, actual_col)

with tab_cost:
    st.markdown("### Cost Analysis")
    if component_col and actual_col:
        top_n = st.slider("Jumlah Top Komponen", min_value=5, max_value=20, value=10)
        chart_top_component(filtered_df, component_col, actual_col, top_n=top_n)

        cost_df = filtered_df.copy()
        cost_df[actual_col] = to_numeric_series(cost_df[actual_col])

        if sv_col:
            cost_df[sv_col] = to_numeric_series(cost_df[sv_col])
            total_sv = cost_df[sv_col].sum()
            cost_summary = (
                cost_df.groupby(component_col, dropna=False)[actual_col]
                .sum()
                .reset_index()
                .sort_values(actual_col, ascending=False)
            )
            cost_summary["Rp/Ekor"] = cost_summary[actual_col] / total_sv if total_sv else np.nan
            st.markdown("### Biaya Rp/Ekor")
            st.dataframe(
                cost_summary.rename(columns={actual_col: "Total Actual"}).head(top_n),
                use_container_width=True,
            )

            fig = px.bar(
                cost_summary.head(top_n),
                x="Rp/Ekor",
                y=component_col,
                orientation="h",
                text_auto=".2f",
                title=f"Top {top_n} Biaya Rp/Ekor",
                color_discrete_sequence=[CP_GOLD],
            )
            fig.update_layout(
                height=max(420, 45 * top_n),
                plot_bgcolor="white",
                paper_bgcolor="white",
                title_font=dict(size=20, color=CP_NAVY),
                yaxis=dict(autorange="reversed"),
                xaxis_title="Rp/Ekor",
                yaxis_title="Komponen",
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Mapping kolom Sales Volume untuk menghitung biaya Rp/Ekor.")
    else:
        st.info("Mapping kolom Komponen dan Actual untuk menampilkan Cost Analysis.")

with tab_simulation:
    st.markdown("### Simulasi GM & BEP")
    st.caption("Rumus dasar: Revenue = ASP × Sales Volume. Gross Profit = Revenue - Total Cost. GM% = Gross Profit / Revenue.")

    default_asp = 60.0
    if asp_col and asp_col in filtered_df.columns:
        asp_series = to_numeric_series(filtered_df[asp_col]).dropna()
        if not asp_series.empty:
            default_asp = float(asp_series.mean())

    default_sv = 27_000_000.0
    if sv_col and sv_col in filtered_df.columns:
        sv_series = to_numeric_series(filtered_df[sv_col]).dropna()
        if not sv_series.empty:
            default_sv = float(sv_series.mean())

    default_cogm = 0.0
    if cogm_col and cogm_col in filtered_df.columns:
        cogm_series = to_numeric_series(filtered_df[cogm_col]).dropna()
        if not cogm_series.empty:
            default_cogm = float(cogm_series.mean())

    c1, c2, c3 = st.columns(3)
    asp = c1.number_input("ASP / Harga Jual Rp/Ekor", value=float(default_asp), step=1.0)
    sales_volume = c2.number_input("Sales Volume Ekor", value=float(default_sv), step=1_000_000.0)
    variable_cost_per_ekor = c3.number_input("Variable Cost / COGM Rp/Ekor", value=float(default_cogm), step=1.0)

    c4, c5, c6 = st.columns(3)
    fixed_cost = c4.number_input("Fixed Cost / Overhead Tetap Rp", value=0.0, step=1_000_000.0)
    target_gm_pct = c5.number_input("Target GM %", value=20.0, step=1.0)
    max_volume = c6.number_input("Maksimum Simulasi Volume Ekor", value=max(50_000_000.0, sales_volume), step=1_000_000.0)

    revenue = asp * sales_volume
    total_variable_cost = variable_cost_per_ekor * sales_volume
    total_cost = total_variable_cost + fixed_cost
    gross_profit = revenue - total_cost
    gm_pct = safe_div(gross_profit, revenue) * 100
    bep_volume = safe_div(fixed_cost, asp - variable_cost_per_ekor) if asp > variable_cost_per_ekor else np.nan

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Revenue", format_rp(revenue))
    k2.metric("Total Cost", format_rp(total_cost))
    k3.metric("Gross Profit", format_rp(gross_profit))
    k4.metric("GM %", f"{format_number(gm_pct, 1)}%")

    k5, k6 = st.columns(2)
    k5.metric("BEP Sales Volume", f"{format_number(bep_volume, 0)} ekor" if not pd.isna(bep_volume) else "-")
    k6.metric("Margin Rp/Ekor", f"Rp {format_number(asp - variable_cost_per_ekor, 1)}")

    sim_volume = np.linspace(1_000_000, max_volume, 40)
    sim = pd.DataFrame({"Sales Volume": sim_volume})
    sim["Revenue"] = sim["Sales Volume"] * asp
    sim["Total Cost"] = sim["Sales Volume"] * variable_cost_per_ekor + fixed_cost
    sim["Gross Profit"] = sim["Revenue"] - sim["Total Cost"]
    sim["GM %"] = sim["Gross Profit"] / sim["Revenue"] * 100

    fig = px.line(
        sim.melt(id_vars=["Sales Volume"], value_vars=["Revenue", "Total Cost", "Gross Profit"], var_name="Metrik", value_name="Nilai"),
        x="Sales Volume",
        y="Nilai",
        color="Metrik",
        markers=True,
        title="Simulasi Revenue, Cost, dan Gross Profit",
        color_discrete_sequence=[CP_GREEN, CP_RED, CP_GOLD],
    )
    fig.update_layout(
        height=460,
        plot_bgcolor="white",
        paper_bgcolor="white",
        title_font=dict(size=20, color=CP_NAVY),
        xaxis_title="Sales Volume",
        yaxis_title="Rp",
        legend_title_text="",
    )
    st.plotly_chart(fig, use_container_width=True)

    fig_gm = px.line(
        sim,
        x="Sales Volume",
        y="GM %",
        markers=True,
        title="Simulasi Gross Margin %",
        color_discrete_sequence=[CP_NAVY],
    )
    fig_gm.add_hline(y=target_gm_pct, line_dash="dash", annotation_text=f"Target GM {target_gm_pct:.1f}%")
    fig_gm.update_layout(
        height=420,
        plot_bgcolor="white",
        paper_bgcolor="white",
        title_font=dict(size=20, color=CP_NAVY),
        xaxis_title="Sales Volume",
        yaxis_title="GM %",
    )
    st.plotly_chart(fig_gm, use_container_width=True)

with tab_data:
    st.markdown("### Data Terfilter")
    st.dataframe(filtered_df, use_container_width=True)

    download_file = make_download_excel(filtered_df)
    st.download_button(
        "Download Data Terfilter ke Excel",
        data=download_file,
        file_name="aquadash_filtered_data.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

    with st.expander("Informasi Mapping Aktif"):
        mapping = {
            "Sheet": selected_sheet,
            "Unit": unit_col,
            "Tahun": year_col,
            "Bulan/Tanggal": month_col,
            "Kategori": category_col,
            "Komponen": component_col,
            "Budget": budget_col,
            "Actual": actual_col,
            "Sales Volume": sv_col,
            "ASP / Unit Price": asp_col,
            "COGM / Cost": cogm_col,
            "Gross Profit": gp_col,
            "Gross Margin %": gm_col,
        }
        st.json(mapping)
