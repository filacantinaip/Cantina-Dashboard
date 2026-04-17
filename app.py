import math
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

# =========================
# CONFIG
# =========================
SHEET_ID = "181uWFxvzRBNaBpXPAAWfhdAgaPUofXBoRdP6MJO0uaY"
GID = "0"
CSV_URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid={GID}"
TZ = ZoneInfo("Europe/Lisbon")
STALE_MINUTES = 20
REFRESH_SECONDS = 60

# =========================
# PAGE
# =========================
st.set_page_config(
    page_title="Cantina · Live Status",
    page_icon="🍽️",
    layout="wide",
)

st.markdown(
    """
    <style>
        :root {
            --bg: #0f0f11;
            --surface: #1a1a1f;
            --border: #2a2a32;
            --text: #e8e8f0;
            --muted: #6b6b80;
            --accent: #e8ff47;
            --accent2: #47c8ff;
            --green: #47ffb0;
            --red: #ff6b47;
            --orange: #ff9f47;
        }
        .stApp {
            background: var(--bg);
            color: var(--text);
        }
        .block-container {
            padding-top: 1.2rem;
            padding-bottom: 1rem;
            max-width: 1200px;
        }
        .hero-label {
            color: var(--accent);
            font-size: 0.72rem;
            letter-spacing: 0.18rem;
            font-weight: 700;
            margin-bottom: 0.35rem;
        }
        .hero-title {
            color: var(--text);
            font-size: 2rem;
            font-weight: 800;
            line-height: 1.05;
            margin-bottom: 0.15rem;
        }
        .hero-subtitle {
            color: var(--muted);
            font-size: 0.92rem;
            margin-bottom: 1.2rem;
        }
        .panel {
            background: linear-gradient(180deg, rgba(26,26,31,0.98) 0%, rgba(18,18,22,0.98) 100%);
            border: 1px solid var(--border);
            border-radius: 22px;
            padding: 18px 18px 16px 18px;
            box-shadow: inset 0 0 0 1px rgba(255,255,255,0.015);
            min-height: 255px;
            position: relative;
            overflow: hidden;
        }
        .panel::before {
            content: "";
            position: absolute;
            inset: 0;
            background-image:
                linear-gradient(rgba(232,255,71,0.035) 1px, transparent 1px),
                linear-gradient(90deg, rgba(232,255,71,0.035) 1px, transparent 1px);
            background-size: 24px 24px;
            opacity: 0.65;
            pointer-events: none;
        }
        .panel-inner {
            position: relative;
            z-index: 2;
        }
        .panel-tag {
            color: var(--accent);
            font-size: 0.68rem;
            letter-spacing: 0.14rem;
            font-weight: 700;
            margin-bottom: 0.7rem;
        }
        .status-wrap {
            display: flex;
            align-items: center;
            gap: 18px;
            margin-bottom: 1rem;
        }
        .status-light {
            width: 64px;
            height: 64px;
            border-radius: 999px;
            box-shadow: 0 0 28px currentColor;
            flex: 0 0 auto;
        }
        .status-title {
            color: var(--text);
            font-size: 1.35rem;
            font-weight: 800;
            line-height: 1.1;
        }
        .status-sub {
            color: var(--muted);
            font-size: 0.83rem;
            margin-top: 0.25rem;
        }
        .metric-label {
            color: var(--muted);
            font-size: 0.68rem;
            letter-spacing: 0.12rem;
            font-weight: 700;
            margin-top: 0.9rem;
            margin-bottom: 0.12rem;
        }
        .metric-big {
            color: var(--text);
            font-size: 3.5rem;
            font-weight: 900;
            line-height: 1;
        }
        .metric-unit {
            color: var(--accent);
            font-size: 1.1rem;
            font-weight: 700;
            margin-left: 0.25rem;
        }
        .mini-boxes {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 12px;
            margin-top: 1rem;
        }
        .mini-box {
            background: rgba(15,15,17,0.95);
            border: 1px solid var(--border);
            border-radius: 14px;
            padding: 12px 14px;
        }
        .mini-label {
            color: var(--muted);
            font-size: 0.63rem;
            letter-spacing: 0.09rem;
            font-weight: 700;
            margin-bottom: 0.32rem;
        }
        .mini-value {
            color: var(--text);
            font-size: 1rem;
            font-weight: 800;
            line-height: 1.15;
        }
        .decision-main {
            color: var(--text);
            font-size: 2rem;
            font-weight: 900;
            line-height: 1.05;
            margin-top: 0.2rem;
            margin-bottom: 0.95rem;
        }
        .decision-chip {
            display: inline-block;
            padding: 0.35rem 0.75rem;
            border-radius: 999px;
            border: 1px solid var(--border);
            font-size: 0.73rem;
            font-weight: 800;
            letter-spacing: 0.08rem;
            margin-bottom: 0.7rem;
        }
        .footer-note {
            color: var(--muted);
            font-size: 0.78rem;
            margin-top: 1rem;
        }
        .dataframe-wrap {
            background: rgba(26,26,31,0.9);
            border: 1px solid var(--border);
            border-radius: 18px;
            padding: 10px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Auto-refresh
st.markdown(
    f"""
    <script>
        setTimeout(function() {{
            window.location.reload();
        }}, {REFRESH_SECONDS * 1000});
    </script>
    """,
    unsafe_allow_html=True,
)

# =========================
# DATA LOAD
# =========================
@st.cache_data(ttl=45)
def load_data() -> pd.DataFrame:
    df = pd.read_csv(CSV_URL)
    df["entrada_ts"] = pd.to_datetime(df["entrada_ts"], errors="coerce", utc=True).dt.tz_convert(TZ)
    df["saida_ts"] = pd.to_datetime(df["saida_ts"], errors="coerce", utc=True).dt.tz_convert(TZ)
    df["tempo_espera_min"] = pd.to_numeric(df["tempo_espera_min"], errors="coerce")
    df["completo"] = df["completo"].astype(str)
    df = df.sort_values("saida_ts").reset_index(drop=True)

    df["dia_semana"] = df["saida_ts"].dt.weekday + 1
    mins = df["saida_ts"].dt.minute.fillna(0).astype(int)
    slot_min = (mins // 15) * 15
    df["slot_15"] = pd.to_datetime(
        df["saida_ts"].dt.strftime("%Y-%m-%d ")
        + df["saida_ts"].dt.hour.fillna(0).astype(int).astype(str).str.zfill(2)
        + ":"
        + slot_min.astype(str).str.zfill(2)
        + ":00"
    )
    df["slot_time"] = df["slot_15"].dt.time
    return df


def slot_time_for(dt: datetime):
    slot_min = (dt.minute // 15) * 15
    return dt.replace(minute=slot_min, second=0, microsecond=0).time()


def classify_signal(wait_now: float | None, is_fresh: bool):
    if (wait_now is None) or (not is_fresh):
        return "SEM DADOS", "#6b6b80"
    if wait_now <= 3:
        return "FLUIDO", "#47ffb0"
    if wait_now <= 7:
        return "NORMAL", "#e8ff47"
    if wait_now <= 12:
        return "CHEIO", "#ff9f47"
    return "MUITO CHEIO", "#ff6b47"


def best_decision(now_wait, wait10, wait20):
    candidates = []
    if pd.notna(now_wait):
        candidates.append(("IR AGORA", now_wait))
    if pd.notna(wait10):
        candidates.append(("ESPERAR 10 MIN", wait10))
    if pd.notna(wait20):
        candidates.append(("ESPERAR 20 MIN", wait20))
    if not candidates:
        return "SEM PREVISÃO"
    return min(candidates, key=lambda x: x[1])[0]


def decision_color(decision: str):
    return {
        "IR AGORA": "#47ffb0",
        "ESPERAR 10 MIN": "#e8ff47",
        "ESPERAR 20 MIN": "#47c8ff",
    }.get(decision, "#6b6b80")


def trend_label(now_wait, wait10, wait20):
    if pd.isna(now_wait) or pd.isna(wait10) or pd.isna(wait20):
        return "Sem tendência", "#6b6b80"
    best_future = min(wait10, wait20)
    if best_future < now_wait - 1:
        return "A melhorar", "#47ffb0"
    if best_future > now_wait + 1:
        return "A piorar", "#ff6b47"
    return "Estável", "#47c8ff"


# =========================
# METRICS
# =========================
df = load_data()
now_local = datetime.now(TZ)
complete_df = df[df["completo"].str.lower().isin(["sim", "true", "1"])]

last_row = complete_df.sort_values("saida_ts").tail(1)
last_ts = None if last_row.empty else last_row.iloc[0]["saida_ts"]
wait_now = None if last_row.empty else float(last_row.iloc[0]["tempo_espera_min"])

minutes_since = None
if last_ts is not None and pd.notna(last_ts):
    minutes_since = (now_local - last_ts.to_pydatetime()).total_seconds() / 60

is_fresh = minutes_since is not None and minutes_since <= STALE_MINUTES
feed_label = "ATUAL" if is_fresh else "DESATUALIZADO"
feed_color = "#47ffb0" if is_fresh else "#ff6b47"

signal_text, signal_color = classify_signal(wait_now, is_fresh)

current_weekday = now_local.weekday() + 1
current_slot = slot_time_for(now_local)

def historical_avg_for(dt: datetime):
    wd = dt.weekday() + 1
    slot = slot_time_for(dt)
    base = complete_df[
        (complete_df["dia_semana"] == wd)
        & (complete_df["slot_time"] == slot)
    ]
    if base.empty:
        return math.nan
    return float(base["tempo_espera_min"].mean())

usual_now = historical_avg_for(now_local)
wait10 = historical_avg_for(now_local + timedelta(minutes=10))
wait20 = historical_avg_for(now_local + timedelta(minutes=20))

if pd.isna(usual_now) or (wait_now is None):
    vs_habitual = "SEM REFERÊNCIA"
else:
    delta_pct = (wait_now - usual_now) / usual_now if usual_now not in [0, None] else 0
    if delta_pct >= 0.25:
        vs_habitual = "PIOR QUE O NORMAL"
    elif delta_pct <= -0.25:
        vs_habitual = "MELHOR QUE O NORMAL"
    else:
        vs_habitual = "DENTRO DO NORMAL"

decision = best_decision(wait_now if is_fresh else math.nan, wait10, wait20)
decision_col = decision_color(decision)
trend_text, trend_col = trend_label(wait_now if is_fresh else math.nan, wait10, wait20)

# =========================
# UI
# =========================
st.markdown("<div class='hero-label'>CANTINA · LIVE STATUS</div>", unsafe_allow_html=True)
st.markdown("<div class='hero-title'>Fila inteligente</div>", unsafe_allow_html=True)
st.markdown(
    f"<div class='hero-subtitle'>Atualizado automaticamente · Hora atual: {now_local.strftime('%H:%M:%S')}</div>",
    unsafe_allow_html=True,
)

col1, col2 = st.columns(2, gap="large")

with col1:
    st.markdown(
        f"""
        <div class='panel'>
          <div class='panel-inner'>
            <div class='panel-tag'>CANTINA · AGORA</div>
            <div class='status-wrap'>
              <div class='status-light' style='background:{signal_color}; color:{signal_color};'></div>
              <div>
                <div class='status-title'>{signal_text}</div>
                <div class='status-sub'>Estado da fila neste momento</div>
              </div>
            </div>
            <div class='metric-label'>TEMPO DE ESPERA</div>
            <div class='metric-big'>{'--' if (wait_now is None or not is_fresh) else int(round(wait_now))}<span class='metric-unit'>min</span></div>
            <div class='mini-boxes'>
              <div class='mini-box'>
                <div class='mini-label'>FEED</div>
                <div class='mini-value' style='color:{feed_color};'>{feed_label}</div>
              </div>
              <div class='mini-box'>
                <div class='mini-label'>VS HABITUAL</div>
                <div class='mini-value' style='color:#47c8ff;'>{vs_habitual}</div>
              </div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col2:
    st.markdown(
        f"""
        <div class='panel'>
          <div class='panel-inner'>
            <div class='panel-tag' style='color:#47c8ff;'>CANTINA · DECISÃO</div>
            <div class='metric-label'>RECOMENDAÇÃO</div>
            <div class='decision-main' style='color:{decision_col};'>{decision}</div>
            <div class='decision-chip' style='color:{trend_col};'>{trend_text}</div>
            <div class='mini-boxes'>
              <div class='mini-box'>
                <div class='mini-label'>DAQUI A 10 MIN</div>
                <div class='mini-value'>{'--' if pd.isna(wait10) else str(int(round(wait10))) + ' min'}</div>
              </div>
              <div class='mini-box'>
                <div class='mini-label'>DAQUI A 20 MIN</div>
                <div class='mini-value'>{'--' if pd.isna(wait20) else str(int(round(wait20))) + ' min'}</div>
              </div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown(
    f"<div class='footer-note'>Último registo observado: {last_ts.strftime('%d/%m/%Y %H:%M:%S') if last_ts is not None and pd.notna(last_ts) else '--'} · Minutos desde último registo: {'--' if minutes_since is None else int(round(minutes_since))}</div>",
    unsafe_allow_html=True,
)

with st.expander("Ver dados recentes"):
    preview = complete_df.sort_values("saida_ts", ascending=False).head(30).copy()
    preview["entrada_ts"] = preview["entrada_ts"].dt.strftime("%d/%m/%Y %H:%M:%S")
    preview["saida_ts"] = preview["saida_ts"].dt.strftime("%d/%m/%Y %H:%M:%S")
    st.dataframe(
        preview[["entrada_ts", "saida_ts", "tempo_espera_min", "completo"]],
        use_container_width=True,
        hide_index=True,
    )
