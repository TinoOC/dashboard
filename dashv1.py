

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit.components.v1 as components
import numpy as np
import math
import feedparser 
from bs4 import BeautifulSoup 
import yfinance as yf
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import threading
import time
import sqlite3
from threading import Lock
import io

# -----------------------------------------------------------------------------
# 1. EMBEDDED DATA
# -----------------------------------------------------------------------------
CSV_DATA = """,DATE,PAIR,Timeframe,SIDE,Order Type,Risk,TP 1,TP 2,TP 3,JE RISQUE,COMBIEN JE PEUX GAGNER (TP1),COMBIEN JE PEUX GAGNER (TP2),COMBIEN JE PEUX GAGNER (TP3),COMBIEN J'AI GAGNE / PERDU,RR,Outcome,PnL_Points,EXECUTION,Price,SL,TP1,TP2,TP3,EXIT PRICE,DD1,DD2,DD3,DD4,DD5,PM1,PM2,PM3,PM4,PM5,TREND,KL,FIB 1,EMA,TL (2/3/4/BR),BREACH,SCREENSHOT,OBS,ENVIRONMENT,SESSION
0,2024-01-02,GBPAUD,H1,SELL,LMT,1.0%,35.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,-1000.0,2.0,LOSS,-1.0,Execute,1.87413,1.87588,1.87063,0.0,0.0,1.87588,17.5,0.0,0.0,0.0,0.0,23.3,0.0,0.0,0.0,0.0,B,Level 2,0.618,50 / 100,3,,x,,,"Range,  Volatile",London
1,2024-01-02,GBPCAD,H1,SELL,LMT,1.0%,30.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,2000.0,2.0,WIN,1.0,Execute,1.693,1.6945,1.69,0.0,0.0,1.69,2.2,0.0,0.0,0.0,0.0,30.0,0.0,0.0,0.0,0.0,B,Level 1,0.786,50 / 100,2,,x,,,"Range,  Volatile",London
2,2024-01-03,GBPCAD,H1,BUY,LMT,1.0%,30.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,2000.0,2.0,WIN,1.0,Execute,1.68885,1.68735,1.69185,0.0,0.0,1.69185,2.0,0.0,0.0,0.0,0.0,30.0,0.0,0.0,0.0,0.0,H,Level 2,0.382,50,3,,x,,,"Range,  Volatile",London
3,2024-01-04,EURAUD,H1,BUY,LMT,1.0%,30.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,-1000.0,2.0,LOSS,-1.0,Execute,1.6277,1.6262,1.6307,0.0,0.0,1.6262,15.0,0.0,0.0,0.0,0.0,10.0,0.0,0.0,0.0,0.0,H,Level 1,0.618,50 / 100,3,,x,,,"Range,  Volatile",London
4,2024-01-04,EURCAD,H1,BUY,LMT,1.0%,20.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,2000.0,2.0,WIN,1.0,Execute,1.456,1.455,1.458,0.0,0.0,1.458,4.0,0.0,0.0,0.0,0.0,20.0,0.0,0.0,0.0,0.0,H,Level 1,0.382,50,3,,x,,,"Range,  Volatile",London
5,2024-01-08,EURCAD,H1,SELL,LMT,1.0%,20.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,-1000.0,2.0,LOSS,-1.0,Execute,1.4636,1.4646,1.4616,0.0,0.0,1.4646,10.0,0.0,0.0,0.0,0.0,13.0,0.0,0.0,0.0,0.0,H,Level 1,0.5,50,2,,x,,,"Range,  Volatile",London
6,2024-01-08,GBPCAD,H1,SELL,LMT,1.0%,30.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,-1000.0,2.0,LOSS,-1.0,Execute,1.69875,1.70025,1.69575,0.0,0.0,1.70025,15.0,0.0,0.0,0.0,0.0,22.0,0.0,0.0,0.0,0.0,H,Level 2,0.618,50 / 100,3,,x,,,"Range,  Volatile",London
7,2024-01-08,GBPAUD,H1,SELL,LMT,1.0%,35.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,0.0,2.0,Running/BE,0.0,Execute,1.9008,1.90255,1.8973,0.0,0.0,1.9008,10.0,0.0,0.0,0.0,0.0,30.0,0.0,0.0,0.0,0.0,H,Level 2,0.618,50 / 100,3,,x,,,"Range,  Volatile",London
8,2024-01-09,EURAUD,H1,SELL,LMT,1.0%,30.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,2000.0,2.0,WIN,1.0,Execute,1.63155,1.63305,1.62855,0.0,0.0,1.62855,3.0,0.0,0.0,0.0,0.0,30.0,0.0,0.0,0.0,0.0,B,Level 2,0.618,50 / 100,2,,x,,,"Range,  Volatile",London
9,2024-01-10,GBPCAD,H1,BUY,LMT,1.0%,30.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,-1000.0,2.0,LOSS,-1.0,Execute,1.7009,1.6994,1.7039,0.0,0.0,1.6994,15.0,0.0,0.0,0.0,0.0,25.0,0.0,0.0,0.0,0.0,H,Level 1,0.618,50 / 100,3,,x,,,"Range,  Volatile",London
10,2024-01-11,GBPAUD,H1,SELL,LMT,1.0%,35.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,2000.0,2.0,WIN,1.0,Execute,1.9068,1.90855,1.9033,0.0,0.0,1.9033,8.0,0.0,0.0,0.0,0.0,35.0,0.0,0.0,0.0,0.0,B,Level 2,0.5,50,2,,x,,,"Range,  Volatile",London
11,2024-01-11,EURAUD,H1,SELL,LMT,1.0%,30.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,2000.0,2.0,WIN,1.0,Execute,1.63725,1.63875,1.63425,0.0,0.0,1.63425,0.5,0.0,0.0,0.0,0.0,30.0,0.0,0.0,0.0,0.0,B,Level 2,0.618,50,3,,x,,,"Range,  Volatile",London
12,2024-01-12,EURCAD,H1,BUY,LMT,1.0%,20.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,2000.0,2.0,WIN,1.0,Execute,1.464,1.463,1.466,0.0,0.0,1.466,5.0,0.0,0.0,0.0,0.0,20.0,0.0,0.0,0.0,0.0,H,Level 1,0.5,50,3,,x,,,"Range,  Volatile",London
13,2024-01-12,EURAUD,H1,BUY,LMT,1.0%,30.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,-1000.0,2.0,LOSS,-1.0,Execute,1.6345,1.633,1.6375,0.0,0.0,1.633,15.0,0.0,0.0,0.0,0.0,10.0,0.0,0.0,0.0,0.0,H,Level 2,0.618,50 / 100,2,,x,,,"Range,  Volatile",London
14,2024-01-15,EURCAD,H1,SELL,LMT,1.0%,20.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,-1000.0,2.0,LOSS,-1.0,Execute,1.4667,1.4677,1.4647,0.0,0.0,1.4677,10.0,0.0,0.0,0.0,0.0,15.0,0.0,0.0,0.0,0.0,H,Level 1,0.382,50,2,,x,,,"Range,  Volatile",London
15,2024-01-15,GBPCAD,H1,SELL,LMT,1.0%,30.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,2000.0,2.0,WIN,1.0,Execute,1.7051,1.7066,1.7021,0.0,0.0,1.7021,5.0,0.0,0.0,0.0,0.0,30.0,0.0,0.0,0.0,0.0,H,Level 1,0.382,50,2,,x,,,"Range,  Volatile",London
16,2024-01-16,GBPAUD,H1,BUY,LMT,1.0%,35.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,-1000.0,2.0,LOSS,-1.0,Execute,1.916,1.91425,1.9195,0.0,0.0,1.91425,17.5,0.0,0.0,0.0,0.0,25.0,0.0,0.0,0.0,0.0,H,Level 1,0.5,50,3,,x,,,"Range,  Volatile",London
17,2024-01-16,EURAUD,H1,BUY,LMT,1.0%,30.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,-1000.0,2.0,LOSS,-1.0,Execute,1.6433,1.6418,1.6463,0.0,0.0,1.6418,15.0,0.0,0.0,0.0,0.0,22.0,0.0,0.0,0.0,0.0,H,Level 1,0.5,50,3,,x,,,"Range,  Volatile",London
18,2024-01-17,EURCAD,H1,BUY,LMT,1.0%,20.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,-1000.0,2.0,LOSS,-1.0,Execute,1.4665,1.4655,1.4685,0.0,0.0,1.4655,10.0,0.0,0.0,0.0,0.0,15.0,0.0,0.0,0.0,0.0,H,Level 2,0.382,50,3,,x,,,"Range,  Volatile",London
19,2024-01-18,GBPCAD,H1,BUY,LMT,1.0%,30.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,2000.0,2.0,WIN,1.0,Execute,1.7135,1.712,1.7165,0.0,0.0,1.7165,5.0,0.0,0.0,0.0,0.0,30.0,0.0,0.0,0.0,0.0,H,Level 1,0.5,50 / 100,2,,x,,,"Range,  Volatile",London
20,2024-01-22,GBPCAD,H1,BUY,LMT,1.0%,30.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,-1000.0,2.0,LOSS,-1.0,Execute,1.70885,1.70735,1.71185,0.0,0.0,1.70735,15.0,0.0,0.0,0.0,0.0,20.0,0.0,0.0,0.0,0.0,H,Level 1,0.618,50 / 100,2,,x,,,"Range,  Volatile",London
21,2024-01-23,EURCAD,H1,SELL,LMT,1.0%,20.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,2000.0,2.0,WIN,1.0,Execute,1.468,1.469,1.466,0.0,0.0,1.466,7.0,0.0,0.0,0.0,0.0,20.0,0.0,0.0,0.0,0.0,B,Level 2,0.382,50,3,,x,,,"Range,  Volatile",London
22,2024-01-24,GBPAUD,H1,BUY,LMT,1.0%,35.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,2000.0,2.0,WIN,1.0,Execute,1.9272,1.92545,1.9307,0.0,0.0,1.9307,2.0,0.0,0.0,0.0,0.0,35.0,0.0,0.0,0.0,0.0,H,Level 1,0.5,50,3,,x,,,"Range,  Volatile",London
23,2024-01-25,GBPCAD,H1,SELL,LMT,1.0%,30.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,2000.0,2.0,WIN,1.0,Execute,1.7135,1.715,1.7105,0.0,0.0,1.7105,8.0,0.0,0.0,0.0,0.0,30.0,0.0,0.0,0.0,0.0,B,Level 1,0.382,50,2,,x,,,"Range,  Volatile",London
24,2024-01-29,EURAUD,H1,SELL,LMT,1.0%,30.0,0.0,0.0,-1000.0,2000.0,0.0,0.0,0.0,2.0,Running/BE,0.0,Execute,1.6496,1.6511,1.6466,0.0,0.0,1.6496,5.0,0.0,0.0,0.0,0.0,25.0,0.0,0.0,0.0,0.0,B,Level 1,0.618,50 / 100,2,,x,,,"Range,  Volatile",London
"""

# -----------------------------------------------------------------------------
# 2. PAGE CONFIGURATION
# -----------------------------------------------------------------------------
st.set_page_config(page_title="Trading Dashboard (Mobile)", layout="wide", initial_sidebar_state="collapsed")

# --- THEME COLORS ---
COLOR_BG_DEEP = "#212121"
COLOR_BG_SOFT = "#383838"
COLOR_ACCENT_GREEN = "#9AC8C1"
COLOR_ACCENT_RED = "#F76C6C"
COLOR_TEXT_MAIN = "#FFFFFF"
COLOR_MAP = {'WIN': COLOR_ACCENT_GREEN, 'LOSS': COLOR_ACCENT_RED, 'Running/BE': '#AB63FA', 'N/A': '#555555'}
LOGO_MAP = {
    "Investing.com": "https://i-invdn-com.investing.com/logos/investing-com-logo-dark.png",
    "CNBC": "https://upload.wikimedia.org/wikipedia/commons/e/e3/CNBC_logo.svg",
    "Wall Street Journal": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4e/The_Wall_Street_Journal_Logo.svg/2560px-The_Wall_Street_Journal_Logo.svg.png"
}

# -----------------------------------------------------------------------------
# 3. CSS STYLING (MOBILE OPTIMIZED)
# -----------------------------------------------------------------------------
st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700&family=Space+Grotesk:wght@600;700&display=swap');
    
    .stApp {{ background-color: {COLOR_BG_DEEP}; font-family: 'Roboto', sans-serif; color: {COLOR_TEXT_MAIN}; }}
    h1, h2, h3, h4 {{ font-family: 'Space Grotesk', sans-serif !important; color: {COLOR_TEXT_MAIN} !important; }}
    
    /* MOBILE CARDS */
    .metric-card {{
        background-color: {COLOR_BG_SOFT};
        border-radius: 12px;
        padding: 15px;
        margin: 5px 0;
        color: {COLOR_TEXT_MAIN} !important;
        box-shadow: 0 4px 12px rgba(0,0,0,0.4);
        height: 110px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        text-align: center;
    }}
    .metric-val {{ font-size: 1.6rem; font-weight: 700; color: {COLOR_TEXT_MAIN}; }}
    .metric-card h3 {{ font-size: 0.9rem !important; margin: 0 !important; color: #aaa !important; }}
    
    /* WIDGETS */
    .tradingview-widget-container {{ border-radius: 12px; overflow: hidden; margin-bottom: 10px; }}
    
    /* NEWS */
    .news-card {{
        background-color: {COLOR_BG_SOFT}; border-radius: 8px; padding: 10px; margin-bottom: 10px;
        display: flex; gap: 10px; height: 100px; overflow: hidden; border: 1px solid #444;
    }}
    .news-img-box {{ width: 80px; height: 80px; flex-shrink: 0; border-radius: 6px; background-color: #eee; }}
    .news-img {{ width: 100%; height: 100%; object-fit: cover; }}
    .news-content {{ flex: 1; display: flex; flex-direction: column; justify-content: space-between; }}
    .news-title {{ font-size: 13px; font-weight: bold; color: #fff; text-decoration: none; line-height: 1.2; }}
    
    /* DELETE BUTTON */
    button[kind="secondary"] {{
        border-color: #F76C6C !important;
        color: #F76C6C !important;
        opacity: 0.8;
    }}
    </style>
    """, unsafe_allow_html=True
)

# -----------------------------------------------------------------------------
# 4. HELPER FUNCTIONS
# -----------------------------------------------------------------------------
def round_pm(val): return math.floor(val * 10) / 10 if not pd.isna(val) else 0.0
def round_dd(val): return math.ceil(val * 10) / 10 if not pd.isna(val) else 0.0

def update_fig_layout(fig):
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color=COLOR_TEXT_MAIN, family="Roboto", size=10),
        xaxis=dict(showgrid=False, zeroline=False, color='#777'),
        yaxis=dict(showgrid=True, gridcolor='#444', zeroline=False, color='#777'), 
        margin=dict(l=10, r=10, t=30, b=10)
    )
    return fig

# -----------------------------------------------------------------------------
# 5. MARKET MONITOR (ALERTS)
# -----------------------------------------------------------------------------
class MarketMonitor:
    def __init__(self):
        self.lock = Lock()
        self.db_file = "orders.db"
        self.thread = None
        self.should_run = True
        self.active_status = False 
        self._init_db()
        self._start_thread()

    def _init_db(self):
        with self.lock:
            conn = sqlite3.connect(self.db_file, check_same_thread=False)
            c = conn.cursor()
            c.execute('''CREATE TABLE IF NOT EXISTS orders
                         (id INTEGER PRIMARY KEY AUTOINCREMENT, Asset TEXT, Direction TEXT, Entry REAL, 
                          SL REAL, TP REAL, Trader TEXT, Status TEXT, Distance REAL, Note TEXT)''')
            conn.commit()
            conn.close()

    def _start_thread(self):
        if self.thread is None or not self.thread.is_alive():
            self.thread = threading.Thread(target=self._monitor_loop, daemon=True)
            self.thread.start()

    def add_order(self, asset, direction, entry, note):
        with self.lock:
            conn = sqlite3.connect(self.db_file, check_same_thread=False)
            c = conn.cursor()
            c.execute("INSERT INTO orders (Asset, Direction, Entry, SL, TP, Trader, Status, Distance, Note) VALUES (?,?,?,0,0,'Mobile','Active',0,?)", (asset, direction, entry, note))
            conn.commit()
            conn.close()

    def get_orders(self):
        with self.lock:
            try:
                conn = sqlite3.connect(self.db_file, check_same_thread=False)
                df = pd.read_sql("SELECT * FROM orders ORDER BY id DESC", conn)
                conn.close()
                return df
            except: return pd.DataFrame()

    def delete_order(self, order_id):
        with self.lock:
            conn = sqlite3.connect(self.db_file, check_same_thread=False)
            c = conn.cursor()
            c.execute("DELETE FROM orders WHERE id = ?", (order_id,))
            conn.commit()
            conn.close()

    def _monitor_loop(self):
        while self.should_run:
            time.sleep(30) # Simple placeholder loop for mobile

@st.cache_resource
def get_monitor(): return MarketMonitor()
monitor = get_monitor()

# -----------------------------------------------------------------------------
# 6. DATA PROCESSING
# -----------------------------------------------------------------------------
@st.cache_data
def load_data_embedded():
    try:
        # READ FROM STRING INSTEAD OF FILE
        df = pd.read_csv(io.StringIO(CSV_DATA))
        
        # Cleanup
        if 'Unnamed: 0' in df.columns: df = df.drop(columns=['Unnamed: 0'])
        df.rename(columns={'Unnamed: 1': 'Timeframe'}, inplace=True)
        
        df['DATE'] = pd.to_datetime(df['DATE'], errors='coerce')
        df = df.dropna(subset=['DATE'])
        df['DayOfWeek'] = df['DATE'].dt.day_name()
        df = df.sort_values('DATE')
        df['WeekISO'] = df['DATE'].dt.strftime('%Y-W%V') 
        df['Year'] = df['DATE'].dt.year 
        
        def get_week_of_month(date):
            if pd.isna(date): return 0
            return (date.day - 1) // 7 + 1
        df['WeekOfMonth'] = "Week " + df['DATE'].apply(get_week_of_month).astype(str)

        if 'EXECUTION' in df.columns:
            df['EXECUTION'] = df['EXECUTION'].astype(str).str.strip().str.lower()
            df = df[~df['EXECUTION'].str.contains("do i have executed", na=False)]
            
        # Outcome Calculation (Simplified for mobile speed)
        def calc_outcome(row):
            sl = pd.to_numeric(row.get('SL', 0), errors='coerce')
            tp = pd.to_numeric(row.get('TP1', 0), errors='coerce')
            if pd.isna(sl) or pd.isna(tp) or sl == 0 or tp == 0: return "N/A"
            # Simple check on result columns if they exist
            for i in range(1, 6):
                dd = pd.to_numeric(row.get(f'DD{i}', 0), errors='coerce')
                pm = pd.to_numeric(row.get(f'PM{i}', 0), errors='coerce')
                if dd >= sl: return "LOSS"
                if pm >= tp: return "WIN"
            return "Running/BE"

        if 'Outcome' not in df.columns:
            df['Outcome'] = df.apply(calc_outcome, axis=1)
            
        df['PnL_Points'] = df['Outcome'].apply(lambda x: 1.0 if x == 'WIN' else (-1.0 if x == 'LOSS' else 0.0))
        
        # Simple sets for mobile speed
        df['Confluence_Set'] = df.apply(lambda x: "Setup" if x['Outcome'] in ['WIN','LOSS'] else "None", axis=1)
        if 'KL' in df.columns:
             df['Confluence_Set'] = df.apply(lambda x: f"{str(x['KL'])}+{str(x.get('FIB 1',''))}", axis=1)

        return df
    except Exception as e:
        st.error(f"Error parsing CSV data: {e}")
        return None

# -----------------------------------------------------------------------------
# 7. METRIC HELPERS
# -----------------------------------------------------------------------------
def card_html(label, value, color=COLOR_TEXT_MAIN):
    return f"""<div class="metric-card"><h3>{label}</h3><div class="metric-val" style="color: {color};">{value}</div></div>"""

def calc_win_rate(sub_df):
    if sub_df.empty: return 0.0
    completed = sub_df[sub_df['Outcome'].isin(['WIN', 'LOSS'])]
    if completed.empty: return 0.0
    wins = len(completed[completed['Outcome'] == 'WIN'])
    return (wins / len(completed)) * 100

def get_detailed_metrics(df_week):
    if df_week.empty: return {'total':0}
    total_rows = len(df_week)
    mask_exec = df_week['EXECUTION'] == 'execute' if 'EXECUTION' in df_week.columns else [True]*len(df_week)
    df_exec = df_week[mask_exec]
    return {'total': total_rows, 'exec': {'count': len(df_exec), 'wr': calc_win_rate(df_exec)}}

def render_metric_card_weekly(title, metrics):
    if metrics['total'] == 0:
        st.markdown(f"""<div class="metric-card"><h3>{title}</h3><p>No data</p></div>""", unsafe_allow_html=True)
        return
    st.markdown(f"""<div class="metric-card"><h3>{title}</h3><div style="font-size:1.2rem; color:#fff">{metrics['exec']['count']} Execs</div><div style="color:{COLOR_ACCENT_GREEN}">WR: {metrics['exec']['wr']:.1f}%</div></div>""", unsafe_allow_html=True)

def display_week_stats(df, label):
    st.markdown(f"#### {label}")
    if df.empty: st.warning("No data"); return
    daily_mask = df['Timeframe'].astype(str).str.lower().isin(['d', 'daily', 'd1'])
    c1, c2 = st.columns(2)
    with c1: render_metric_card_weekly("Daily", get_detailed_metrics(df[daily_mask]))
    with c2: render_metric_card_weekly("Intraday", get_detailed_metrics(df[~daily_mask]))

# -----------------------------------------------------------------------------
# 8. PAGES
# -----------------------------------------------------------------------------
def page_dashboard(df):
    # Year Filter
    if 'Year' in df.columns:
        years = sorted(df['Year'].unique().tolist(), reverse=True)
        sel_year = st.sidebar.selectbox("Year", ["All"] + years)
        if sel_year != "All": df = df[df['Year'] == sel_year]

    # --- TOP WIDGETS (STACKED VERTICALLY FOR MOBILE) ---
    
    # 1. TradingView List (350px)
    st.markdown("### 📝 Watchlist")
    components.html(
        """
        <div class="tradingview-widget-container">
          <div class="tradingview-widget-container__widget"></div>
          <script type="text/javascript" src="https://s3.tradingview.com/external-embedding/embed-widget-market-overview.js" async>
          {
          "colorTheme": "dark",
          "dateRange": "12M",
          "showChart": false,
          "locale": "en",
          "largeChartUrl": "",
          "isTransparent": true,
          "showSymbolLogo": true,
          "width": "100%",
          "height": "350",
          "tabs": [
            {
              "title": "Watchlist",
              "symbols": [
                { "s": "TVC:GOLD", "d": "GOLD" }, { "s": "OANDA:XAUUSD", "d": "XAUUSD" },
                { "s": "OANDA:XAGUSD", "d": "XAGUSD" }, { "s": "FX:GBPAUD", "d": "GBPAUD" },
                { "s": "FX:GBPCAD", "d": "GBPCAD" }, { "s": "FX:GBPCHF", "d": "GBPCHF" },
                { "s": "FX:GBPJPY", "d": "GBPJPY" }, { "s": "FX:GBPNZD", "d": "GBPNZD" },
                { "s": "FX:GBPUSD", "d": "GBPUSD" }, { "s": "FX:EURAUD", "d": "EURAUD" },
                { "s": "FX:EURCAD", "d": "EURCAD" }, { "s": "FX:EURCHF", "d": "EURCHF" },
                { "s": "FX:EURGBP", "d": "EURGBP" }, { "s": "FX:EURJPY", "d": "EURJPY" },
                { "s": "FX:EURNZD", "d": "EURNZD" }, { "s": "FX:EURUSD", "d": "EURUSD" },
                { "s": "FX:USDCAD", "d": "USDCAD" }, { "s": "FX:USDCHF", "d": "USDCHF" },
                { "s": "FX:USDJPY", "d": "USDJPY" }, { "s": "FX:USDTRY", "d": "USDTRY" },
                { "s": "FX:USDZAR", "d": "USDZAR" }, { "s": "FX:AUDCAD", "d": "AUDCAD" },
                { "s": "FX:AUDCHF", "d": "AUDCHF" }, { "s": "FX:AUDJPY", "d": "AUDJPY" },
                { "s": "FX:AUDNZD", "d": "AUDNZD" }, { "s": "FX:AUDUSD", "d": "AUDUSD" },
                { "s": "FX:NZDCAD", "d": "NZDCAD" }, { "s": "FX:NZDJPY", "d": "NZDJPY" },
                { "s": "FX:NZDUSD", "d": "NZDUSD" }, { "s": "TVC:DXY", "d": "DXY" },
                { "s": "OANDA:JP225", "d": "J225" }, { "s": "FX:NZDCHF", "d": "NZDCHF" },
                { "s": "FOREXCOM:NSXUSD", "d": "US100" }, { "s": "FOREXCOM:DJI", "d": "US30" },
                { "s": "FOREXCOM:SPXUSD", "d": "US500" }, { "s": "TVC:USOIL", "d": "XTIUSD" },
                { "s": "NASDAQ:AAPL", "d": "AAPL" }, { "s": "EURONEXT:AIR", "d": "AIR" },
                { "s": "NASDAQ:AMD", "d": "AMD" }, { "s": "NASDAQ:AMZN", "d": "AMZN" }
              ]
            }
          ]
        }
          </script>
        </div>
        """,
        height=350,
    )

    # 2. Heatmap (300px)
    st.markdown("### 🔥 Heatmap")
    components.html(
        """
        <div class="tradingview-widget-container">
          <div class="tradingview-widget-container__widget"></div>
          <script type="text/javascript" src="https://s3.tradingview.com/external-embedding/embed-widget-forex-heat-map.js" async>
          {
          "width": "100%",
          "height": 300,
          "currencies": ["EUR", "USD", "JPY", "GBP", "AUD", "CAD"],
          "isTransparent": true,
          "colorTheme": "dark",
          "locale": "en"
        }
          </script>
        </div>
        """,
        height=300
    )

    # --- METRICS (2x2 GRID) ---
    st.divider()
    valid = df[df['Outcome'].isin(['WIN', 'LOSS'])]
    wr = (len(valid[valid['Outcome']=='WIN']) / len(valid) * 100) if not valid.empty else 0
    
    m1, m2 = st.columns(2)
    with m1: st.markdown(card_html("Total", len(df)), unsafe_allow_html=True)
    with m2: st.markdown(card_html("Win Rate", f"{wr:.1f}%", COLOR_ACCENT_GREEN if wr>=50 else COLOR_ACCENT_RED), unsafe_allow_html=True)
    
    m3, m4 = st.columns(2)
    with m3: st.markdown(card_html("Wins", len(valid[valid['Outcome']=='WIN']), COLOR_ACCENT_GREEN), unsafe_allow_html=True)
    with m4: st.markdown(card_html("Losses", len(valid[valid['Outcome']=='LOSS']), COLOR_ACCENT_RED), unsafe_allow_html=True)

    if st.session_state.drilldown_filters is not None: show_drilldown(df)

    # --- CHARTS ---
    st.divider()
    
    # Equity Curve
    st.markdown("### 📈 Equity")
    if not df.empty:
        df_eq = df.sort_values('DATE').copy()
        df_eq['Cumulative'] = df_eq['PnL_Points'].cumsum()
        fig = px.line(df_eq, x='DATE', y='Cumulative')
        fig.update_traces(line_color=COLOR_ACCENT_GREEN)
        st.plotly_chart(update_fig_layout(fig), use_container_width=True)

    # Pie Chart
    st.markdown("### 🍰 Outcomes")
    if not df.empty:
        fig_pie = px.pie(df, names='Outcome', hole=0.6, color='Outcome', color_discrete_map=COLOR_MAP)
        fig_pie.update_layout(showlegend=False, margin=dict(t=0,b=0,l=0,r=0), height=250)
        st.plotly_chart(fig_pie, use_container_width=True)

def page_weekly_reports(df):
    st.title("Reports")
    tab1, tab2 = st.tabs(["Analysis", "Calendar"])
    
    with tab1:
        # Simple Week Selection
        if 'WeekISO' in df.columns:
            weeks = sorted(df['WeekISO'].unique(), reverse=True)
            sel_week = st.selectbox("Select Week", weeks)
            display_week_stats(df[df['WeekISO'] == sel_week], sel_week)
            
    with tab2:
        components.html(
            """<div class="tradingview-widget-container"><div class="tradingview-widget-container__widget"></div><script type="text/javascript" src="https://s3.tradingview.com/external-embedding/embed-widget-events.js" async>{ "width": "100%", "height": "500", "colorTheme": "dark", "isTransparent": true, "locale": "en", "importanceFilter": "-1,0,1" }</script></div>""",
            height=500
        )

def page_pending_orders(df):
    st.title("Alerts ⚡")
    
    with st.expander("➕ New Alert"):
        c1, c2 = st.columns(2)
        asset = c1.selectbox("Asset", ["EURUSD","XAUUSD","GBPUSD","US30"])
        direction = c2.selectbox("Dir", ["BUY", "SELL"])
        entry = st.number_input("Entry", format="%.5f")
        if st.button("Add", use_container_width=True):
            monitor.add_order(asset, direction, entry, "")
            st.rerun()

    orders = monitor.get_orders()
    if not orders.empty:
        for i, row in orders.iterrows():
            col1, col2, col3 = st.columns([2, 1, 1])
            with col1:
                st.markdown(f"**{row['Asset']}** ({row['Direction']})")
                st.caption(f"@{row['Entry']} | Dist: **{row['Distance']:.1f}**")
            with col2:
                st.markdown(f"Status: {row['Status']}")
            with col3:
                if st.button("🗑️", key=f"del_{row['id']}"):
                    monitor.delete_order(row['id'])
                    st.rerun()
            st.divider()

# -----------------------------------------------------------------------------
# 9. MAIN APP
# -----------------------------------------------------------------------------
def main():
    # Auto Load Data
    df_processed = load_data_embedded()
    
    if df_processed is not None:
        # Navigation (Top for mobile ease)
        page = st.radio("Go to:", ["Dashboard", "Reports", "Alerts"], horizontal=True, label_visibility="collapsed")
        
        if page == "Dashboard": page_dashboard(df_processed)
        elif page == "Reports": page_weekly_reports(df_processed)
        elif page == "Alerts": page_pending_orders(df_processed)
    else:
        st.error("⚠️ Failed to load embedded data.")

if __name__ == "__main__":
    main()
