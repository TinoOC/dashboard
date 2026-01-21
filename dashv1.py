import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit.components.v1 as components
import numpy as np
import math
import feedparser 
import datetime
from bs4 import BeautifulSoup 
import yfinance as yf
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import threading
import time
import os
import sqlite3
from threading import Lock
import io

# -----------------------------------------------------------------------------
# 1. EMBEDDED DATA (NO UPLOAD NEEDED)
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
# 2. PAGE CONFIGURATION & INITIALIZATION
# -----------------------------------------------------------------------------
st.set_page_config(page_title="Trading Journal Dashboard", layout="wide", initial_sidebar_state="collapsed")

# [FIX] Initialize session state BEFORE usage
if 'drilldown_filters' not in st.session_state: st.session_state.drilldown_filters = None
for key in ['key_eq', 'key_pie', 'key_day', 'key_week', 'key_best_set', 'key_worst_set', 'key_best_factor', 'key_worst_factor', 'key_barcode']:
    if key not in st.session_state: st.session_state[key] = 0
if 'skip_upload' not in st.session_state: st.session_state.skip_upload = False

# --- THEME COLORS ---
COLOR_BG_DEEP = "#212121"
COLOR_BG_SOFT = "#383838"
COLOR_ACCENT_GREEN = "#9AC8C1"
COLOR_ACCENT_RED = "#F76C6C"
COLOR_TEXT_MAIN = "#FFFFFF"
COLOR_TAG_ORANGE = "#E69F73"
COLOR_TAG_TEAL = "#8EB8B1" 
COLOR_TAG_GREY = "#666666"
COLOR_ZONE_GREEN = "rgba(154, 200, 193, 0.15)"
COLOR_ZONE_RED = "rgba(247, 108, 108, 0.15)"

# --- CHART COLOR MAP ---
COLOR_MAP = {
    'WIN': COLOR_ACCENT_GREEN,
    'LOSS': COLOR_ACCENT_RED,
    'Running/BE': '#AB63FA',
    'N/A': '#555555'
}

# --- BRANDED LOGOS FOR NEWS ---
LOGO_MAP = {
    "Investing.com": "https://i-invdn-com.investing.com/logos/investing-com-logo-dark.png",
    "CNBC": "https://upload.wikimedia.org/wikipedia/commons/e/e3/CNBC_logo.svg",
    "Wall Street Journal": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4e/The_Wall_Street_Journal_Logo.svg/2560px-The_Wall_Street_Journal_Logo.svg.png",
    "MarketWatch": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/66/MarketWatch_logo.svg/1200px-MarketWatch_logo.svg.png"
}

# --- ALIGNMENT ---
ROW_HEIGHT_PX = 65
HEADER_HEIGHT_PX = 55 

# -----------------------------------------------------------------------------
# 3. CSS STYLING
# -----------------------------------------------------------------------------
st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700&family=Space+Grotesk:wght@600;700&display=swap');
    
    :root {{
        --row-height: {ROW_HEIGHT_PX}px;
        --header-height: {HEADER_HEIGHT_PX}px;
    }}

    .stApp {{
        background-color: {COLOR_BG_DEEP};
        font-family: 'Roboto', sans-serif;
        color: {COLOR_TEXT_MAIN};
    }}
    
    /* TITLES */
    h1, h2, h3, h4, .group-header-text {{
        font-family: 'Space Grotesk', sans-serif !important;
        color: {COLOR_TEXT_MAIN} !important;
    }}
    
    [data-testid="stSidebar"] {{
        background-color: {COLOR_BG_SOFT};
        border-right: 1px solid #444;
    }}
    
    /* TABS */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 10px;
        background-color: transparent;
        border-bottom: 2px solid #444;
        overflow-x: auto;
    }}
    .stTabs [data-baseweb="tab"] {{
        height: 60px;
        white-space: nowrap;
        background-color: transparent !important;
        border-radius: 0px;
        flex: 1 !important;
        display: flex;
        align-items: center;
        justify-content: center;
    }}
    
    /* CARDS - MOBILE OPTIMIZED */
    .metric-card {{
        background-color: {COLOR_BG_SOFT};
        border-radius: 12px;
        padding: 20px;
        margin: 5px 0;
        color: {COLOR_TEXT_MAIN} !important;
        border: none;
        box-shadow: 0 4px 12px rgba(0,0,0,0.4);
        height: 140px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        text-align: center;
    }}
    .metric-val {{
        font-size: 1.8rem;
        font-weight: 700;
        color: {COLOR_TEXT_MAIN};
        font-family: 'Roboto', sans-serif; 
    }}
    .metric-card h3 {{
        margin: 0 !important;
        font-size: 1.1rem !important;
    }}
    
    /* NEWS */
    .news-card {{
        background-color: {COLOR_BG_SOFT};
        border-radius: 8px;
        padding: 12px;
        margin-bottom: 15px;
        transition: transform 0.2s;
        border: 1px solid #444;
        display: flex;
        gap: 15px;
        align-items: flex-start;
        height: 140px; 
        overflow: hidden;
    }}
    .news-card:hover {{
        transform: translateY(-3px);
        background-color: #404040;
        border-color: {COLOR_ACCENT_GREEN};
    }}
    .news-img-box {{
        width: 85px; height: 85px; flex-shrink: 0; border-radius: 6px; background-color: #eee; overflow: hidden; display: flex; align-items: center; justify-content: center; padding: 5px;
    }}
    .news-img {{ width: 100%; height: 100%; object-fit: cover; }}
    .news-content {{ flex: 1; display: flex; flex-direction: column; justify-content: space-between; height: 100%; }}
    .news-title {{ font-family: 'Space Grotesk', sans-serif; font-size: 15px; font-weight: bold; color: #fff; line-height: 1.2; text-decoration: none; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }}
    .news-title:hover {{ color: {COLOR_ACCENT_GREEN}; }}
    .news-meta {{ font-family: 'Roboto', sans-serif; font-size: 11px; color: #888; margin-top: auto; }}
    
    /* TABLE */
    .table-container {{ width: 100%; overflow-x: auto; border-radius: 12px; background-color: {COLOR_BG_SOFT}; box-shadow: 0 4px 10px rgba(0,0,0,0.2); }}
    .currency-table {{ width: 100%; min-width: 800px; border-collapse: collapse; border-spacing: 0; font-family: 'Roboto', sans-serif; table-layout: fixed; }}
    .zone-title {{ text-align: center; font-size: 0.9em; letter-spacing: 1px; padding: 12px 0; border-bottom: 1px solid #555; background-color: {COLOR_BG_SOFT} !important; position: relative; z-index: 100; }}
    .currency-table th.zone-header {{ font-family: 'Space Grotesk', sans-serif !important; font-weight: 700; color: #FFFFFF; font-size: 13px; text-transform: uppercase; letter-spacing: 0.5px; padding: 15px 5px; border-bottom: 2px solid #555; vertical-align: bottom; background-color: {COLOR_BG_SOFT} !important; position: relative; z-index: 100; }}
    .currency-table td {{ height: var(--row-height); padding: 0 5px; text-align: center; color: {COLOR_TEXT_MAIN}; font-size: 18px; font-weight: 500; position: relative; cursor: default; border-bottom: 1px solid #444; vertical-align: middle; }}
    .group-cell {{ font-family: 'Space Grotesk', sans-serif !important; font-weight: 700; color: #ddd !important; text-align: left !important; padding-left: 20px !important; font-size: 16px !important; border-right: 2px solid #444; background-color: {COLOR_BG_SOFT}; position: relative; z-index: 50; }}
    .win-zone {{ background-color: {COLOR_ZONE_GREEN}; }}
    .loss-zone {{ background-color: {COLOR_ZONE_RED}; }}
    
    /* DELETE BUTTON */
    button[kind="secondary"] {{
        border-color: #F76C6C !important;
        color: #F76C6C !important;
        opacity: 0.8;
    }}
    button[kind="secondary"]:hover {{
        background-color: #F76C6C !important;
        color: white !important;
        opacity: 1;
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# -----------------------------------------------------------------------------
# 4. HELPER FUNCTIONS
# -----------------------------------------------------------------------------
def round_pm(val):
    if pd.isna(val): return 0.0
    return math.floor(val * 10) / 10

def round_dd(val):
    if pd.isna(val): return 0.0
    return math.ceil(val * 10) / 10

def update_fig_layout(fig):
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(color=COLOR_TEXT_MAIN, family="Roboto"),
        xaxis=dict(showgrid=False, zeroline=False, color='#777'),
        yaxis=dict(showgrid=True, gridcolor='#444', zeroline=False, color='#777', fixedrange=False),
        margin=dict(l=10, r=10, t=30, b=10) # Optimized margins
    )
    return fig

@st.dialog("Drill Down: Trade Details", width="large")
def show_drilldown(full_df):
    filters = st.session_state.drilldown_filters
    if filters is not None:
        col_name = filters['col']
        col_value = filters['val']
        outcome = filters['outcome']
        if outcome:
            view_mode = st.radio("Filter View:", [f"Show Only {outcome}s", f"Show All Trades for {col_value}"], horizontal=True, label_visibility="collapsed")
            if "Only" in view_mode:
                if col_name == 'temp_set':
                     data = full_df[(full_df['Confluence_Set'] == col_value) & (full_df['Outcome'] == outcome)]
                elif col_name == 'temp_filter':
                     real_col = filters.get('real_col')
                     if real_col:
                         temp_df = full_df[full_df[real_col].astype(str).str.contains(col_value, case=False, na=False, regex=True)]
                         data = temp_df[temp_df['Outcome'] == outcome]
                     else:
                        data = full_df[full_df['Outcome'] == outcome]
                else:
                    data = full_df[(full_df[col_name] == col_value) & (full_df['Outcome'] == outcome)]
            else:
                if col_name == 'temp_set':
                     data = full_df[full_df['Confluence_Set'] == col_value]
                elif col_name == 'temp_filter':
                     real_col = filters.get('real_col')
                     if real_col:
                        data = full_df[full_df[real_col].astype(str).str.contains(col_value, case=False, na=False, regex=True)]
                     else:
                        data = full_df
                else:
                    data = full_df[full_df[col_name] == col_value]
        else:
            if col_name == 'temp_filter':
                 real_col = filters.get('real_col')
                 if real_col:
                    data = full_df[full_df[real_col].astype(str).str.contains(col_value, case=False, na=False, regex=True)]
                 else:
                    data = full_df
            else:
                data = full_df[full_df[col_name] == col_value]

        st.write(f"Found **{len(data)}** trades.")
        def highlight_rows_local(row):
            style = ''
            outcome = row.get('Outcome', '')
            if outcome == 'WIN':
                style = f'background-color: rgba(154, 200, 193, 0.2); color: white;' 
            elif outcome == 'LOSS':
                style = f'background-color: rgba(247, 108, 108, 0.2); color: white;'
            return [style] * len(row)
            
        # Using applymap for compatibility with older pandas versions
        styled_data = data.style.apply(highlight_rows_local, axis=1)
        priority_cols = ["DATE", "PAIR", "Timeframe", "SIDE", "Outcome", "PnL_Points", "KL", "FIB 1", "EMA_Count", "SCREENSHOT", "OBS", "ENVIRONMENT"]
        all_cols = data.columns.tolist()
        final_cols = [c for c in priority_cols if c in all_cols]
        final_cols += [c for c in all_cols if c not in priority_cols]
        st.dataframe(styled_data, use_container_width=True, column_order=final_cols)
        
        if st.button("Close & Clear Selection"):
            st.session_state.drilldown_filters = None
            st.rerun()

# -----------------------------------------------------------------------------
# 5. ALERTS & PENDING ORDERS HELPERS
# -----------------------------------------------------------------------------
DB_FILE = "orders.db"

def generate_alert_html(asset, direction, current_price, entry, sl, tp, trader, distance, note):
    img_html = ""
    if note and "http" in str(note) and any(x in str(note).lower() for x in ['.png', '.jpg', '.jpeg', 'tradingview', 'prnt']):
        img_html = f"<div style='margin-top:15px; border-top:1px solid #eee; padding-top:10px;'><b>📸 Chart:</b><br><img src='{note}' style='max-width:100%; border-radius:8px; margin-top:5px;'></div>"
    
    return f"""
    <!DOCTYPE html>
    <html><head><meta charset='UTF-8'>
    <style>
    body {{ font-family: Arial, sans-serif; background-color: #f4f4f4; padding: 20px; }}
    .container {{ background-color: #ffffff; padding: 25px; border-radius: 8px; max-width: 600px; margin: auto; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }}
    h2 {{ color: #d9534f; margin-top: 0; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
    td {{ padding: 10px; border-bottom: 1px solid #eeeeee; font-size: 15px; }}
    .label {{ font-weight: bold; width: 40%; color: #555; }}
    .val {{ font-weight: bold; color: #333; }}
    .cta {{ display: inline-block; margin-top: 25px; padding: 12px 25px; background-color: #007bff; color: #ffffff; text-decoration: none; border-radius: 5px; font-weight: bold; }}
    .footer {{ font-size: 12px; color: #888888; margin-top: 20px; }}
    </style></head><body>
    <div class='container'>
    <h2>🚨 Trade Alert: {asset}</h2>
    <table>
    <tr><td class='label'>➡️ Direction:</td><td class='val' style='color:{"green" if direction=="BUY" else "red"}'>{direction}</td></tr>
    <tr><td class='label'>⚡ Current Price:</td><td class='val'>{current_price}</td></tr>
    <tr><td class='label'>🎯 Entry Price:</td><td class='val'>{entry}</td></tr>
    <tr><td class='label'>📏 Distance:</td><td class='val'>{distance} pips</td></tr>
    <tr><td class='label'>🛑 Stop Loss:</td><td class='val'>{sl}</td></tr>
    <tr><td class='label'>✅ Take Profit:</td><td class='val'>{tp}</td></tr>
    </table>
    {f"<p><b>📝 Note:</b> {note}</p>" if note and not img_html else ""}
    {img_html}
    <div style="text-align: center;">
        <a class='cta' href='https://www.tradingview.com/chart/?symbol={asset}' target='_blank'>📈 View Chart</a>
    </div>
    <div class='footer'>Sent automatically by Evolutive Dashboard</div>
    </div></body></html>
    """

class MarketMonitor:
    def __init__(self):
        self.lock = Lock()
        self.db_file = DB_FILE
        self.thread = None
        self.should_run = True
        self.credentials = {"user": "", "pass": "", "to": ""}
        self.active_status = False 
        self._init_db()
        self._start_thread()

    def _init_db(self):
        with self.lock:
            conn = sqlite3.connect(self.db_file, check_same_thread=False)
            c = conn.cursor()
            try:
                c.execute("SELECT Note, Entry FROM orders LIMIT 1")
            except:
                c.execute("DROP TABLE IF EXISTS orders")
            c.execute('''CREATE TABLE IF NOT EXISTS orders
                         (id INTEGER PRIMARY KEY AUTOINCREMENT,
                          Asset TEXT, Direction TEXT, Entry REAL, SL REAL, TP REAL, 
                          Trader TEXT, Status TEXT, Distance REAL, Note TEXT)''')
            conn.commit()
            conn.close()

    def _start_thread(self):
        if self.thread is None or not self.thread.is_alive():
            self.should_run = True
            self.thread = threading.Thread(target=self._monitor_loop, daemon=True)
            self.thread.start()

    def update_settings(self, user, password, receivers, active):
        self.credentials = {"user": user, "pass": password, "to": receivers}
        self.active_status = active
        self._start_thread()

    def get_orders(self):
        with self.lock:
            try:
                conn = sqlite3.connect(self.db_file, check_same_thread=False)
                df = pd.read_sql("SELECT * FROM orders ORDER BY id DESC", conn)
                conn.close()
                return df
            except: return pd.DataFrame()

    def add_order(self, asset, direction, entry, sl, tp, trader, note):
        with self.lock:
            conn = sqlite3.connect(self.db_file, check_same_thread=False)
            c = conn.cursor()
            c.execute("INSERT INTO orders (Asset, Direction, Entry, SL, TP, Trader, Status, Distance, Note) VALUES (?,?,?,?,?,?,?,?,?)",
                      (asset, direction, entry, sl, tp, trader, 'Active', 0.0, note))
            conn.commit()
            conn.close()

    def delete_order(self, order_id):
        with self.lock:
            conn = sqlite3.connect(self.db_file, check_same_thread=False)
            c = conn.cursor()
            c.execute("DELETE FROM orders WHERE id = ?", (order_id,))
            conn.commit()
            conn.close()

    def clear_orders(self):
        with self.lock:
            conn = sqlite3.connect(self.db_file, check_same_thread=False)
            c = conn.cursor()
            c.execute("DELETE FROM orders")
            conn.commit()
            conn.close()

    def update_metrics(self, order_id, dist, status=None):
        with self.lock:
            conn = sqlite3.connect(self.db_file, check_same_thread=False)
            c = conn.cursor()
            if status:
                c.execute("UPDATE orders SET Distance = ?, Status = ? WHERE id = ?", (dist, status, order_id))
            else:
                c.execute("UPDATE orders SET Distance = ? WHERE id = ?", (dist, order_id))
            conn.commit()
            conn.close()

    def _monitor_loop(self):
        while self.should_run:
            if self.active_status:
                try:
                    df = self.get_orders()
                    if not df.empty:
                        active = df[df['Status'] == 'Active'].copy()
                        if not active.empty:
                            tickers = active['Asset'].unique().tolist()
                            y_syms = [self._get_y_sym(t) for t in tickers]
                            data = yf.download(" ".join(y_syms), period="1d", interval="1m", progress=False, ignore_tz=True)
                            
                            prices = {}
                            if not data.empty and 'Close' in data:
                                last = data['Close'].iloc[-1]
                                if isinstance(last, pd.Series):
                                    for sym in y_syms:
                                        val = None
                                        if sym in last.index: val = last[sym]
                                        elif sym.replace('=X','').replace('=F','') in last.index: 
                                            val = last[sym.replace('=X','').replace('=F','')]
                                        if val is not None and not pd.isna(val):
                                            prices[sym] = float(val)
                                else:
                                    prices[y_syms[0]] = float(last)

                            for idx, row in active.iterrows():
                                sym = self._get_y_sym(row['Asset'])
                                if sym in prices:
                                    curr = prices[sym]
                                    mult = 100 if 'JPY' in row['Asset'].upper() else 10000
                                    try:
                                        entry = float(row['Entry'])
                                        dist = abs(curr - entry) * mult
                                        new_stat = None
                                        if dist <= 30: 
                                            if self._send_email(row, curr, dist):
                                                new_stat = 'Alert Sent'
                                        self.update_metrics(row['id'], round(dist, 1), new_stat)
                                    except: pass
                except: pass
            time.sleep(30)

    def _get_y_sym(self, ticker):
        m = {'US30':'^DJI', 'NAS100':'^IXIC', 'DAX':'^GDAXI', 'BTCUSD':'BTC-USD', 'GOLD':'GC=F', 'XAUUSD':'GC=F'}
        return m.get(ticker.upper(), f"{ticker.upper()}=X")

    def _send_email(self, row, price, dist):
        c = self.credentials
        if not c['user'] or not c['pass']: return False
        try:
            msg = MIMEMultipart()
            msg['From'] = c['user']
            msg['To'] = c['to']
            msg['Subject'] = f"⚠️ Trade Alert: {row['Asset']} @ {row['Entry']}"
            html = generate_alert_html(row['Asset'], row['Direction'], f"{price:.5f}", f"{row['Entry']:.5f}", f"{row['SL']:.5f}", f"{row['TP']:.5f}", row['Trader'], f"{dist:.1f}", row['Note'])
            msg.attach(MIMEText(html, 'html'))
            server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
            server.login(c['user'], c['pass'])
            server.send_message(msg)
            server.quit()
            return True
        except: return False

@st.cache_resource
def get_monitor_v5(): return MarketMonitor()
monitor = get_monitor_v5()

# -----------------------------------------------------------------------------
# 6. WEEKLY REPORT HELPERS
# -----------------------------------------------------------------------------
def _get_image_from_entry(entry):
    if 'media_content' in entry:
        for media in entry.media_content:
            if 'image' in media.get('type', '') or 'medium' in media: return media['url']
    if 'links' in entry:
        for link in entry.links:
            if 'image' in link.get('type', ''): return link['href']
    if 'media_thumbnail' in entry: return entry.media_thumbnail[0]['url']
    if 'summary' in entry:
        soup = BeautifulSoup(entry.summary, 'html.parser')
        img = soup.find('img')
        if img and img.get('src'): return img['src']
    return None

@st.cache_data(ttl=900)
def fetch_rss_feeds():
    sources = [
        ("Investing.com", "https://www.investing.com/rss/news_1.rss"),
        ("CNBC", "https://www.cnbc.com/id/10000664/device/rss/rss.html"),
        ("Wall Street Journal", "https://feeds.a.dj.com/rss/RSSMarketsMain.xml"),
        ("MarketWatch", "http://feeds.marketwatch.com/marketwatch/topstories/")
    ]
    news_data = {} 
    for source_name, url in sources:
        try:
            feed = feedparser.parse(url)
            items = []
            for entry in feed.entries[:6]: 
                img_url = _get_image_from_entry(entry)
                if not img_url: img_url = LOGO_MAP.get(source_name, "")
                items.append({
                    "title": entry.title,
                    "link": entry.link,
                    "published": entry.published[:16] if 'published' in entry else "",
                    "summary": entry.summary[:120] + "..." if 'summary' in entry else "",
                    "image": img_url
                })
            news_data[source_name] = items
        except: continue
    return news_data

def calc_win_rate(sub_df):
    if sub_df.empty: return 0.0
    completed = sub_df[sub_df['Outcome'].isin(['WIN', 'LOSS'])]
    if completed.empty: return 0.0
    wins = len(completed[completed['Outcome'] == 'WIN'])
    return (wins / len(completed)) * 100

def get_detailed_metrics(df_week):
    if df_week.empty: return {'total':0}
    total_rows = len(df_week)
    mask_exec = df_week['EXECUTION'] == 'execute'
    df_exec = df_week[mask_exec]
    cnt_exec = len(df_exec)
    rate_exec = (cnt_exec / total_rows * 100) if total_rows > 0 else 0
    wr_exec = calc_win_rate(df_exec)
    mask_miss = (df_week['EXECUTION'].str.contains('miss', na=False)) & (df_week['EXECUTION'] != 'raté')
    df_miss = df_week[mask_miss]
    cnt_miss = len(df_miss)
    rate_miss = (cnt_miss / total_rows * 100) if total_rows > 0 else 0
    wr_miss = calc_win_rate(df_miss)
    mask_cancel = df_week['EXECUTION'] == 'cancel'
    df_cancel = df_week[mask_cancel]
    cnt_cancel = len(df_cancel)
    wr_cancel = calc_win_rate(df_cancel)
    mask_rate = df_week['EXECUTION'] == 'raté'
    df_rate = df_week[mask_rate]
    cnt_rate = len(df_rate)
    wr_rate = calc_win_rate(df_rate)
    return {'total': total_rows, 'exec': {'count': cnt_exec, 'rate': rate_exec, 'wr': wr_exec}, 'miss': {'count': cnt_miss, 'rate': rate_miss, 'wr': wr_miss}, 'cancel': {'count': cnt_cancel, 'wr': wr_cancel}, 'rate': {'count': cnt_rate, 'wr': wr_rate}}

def render_metric_card_weekly(title, metrics):
    if metrics['total'] == 0:
        st.markdown(f"""<div class="metric-card"><h3>{title}</h3><p>No data</p></div>""", unsafe_allow_html=True)
        return
    def get_wr_color(wr):
        if wr >= 50: return COLOR_TAG_TEAL
        if wr > 0: return COLOR_TAG_ORANGE   
        return COLOR_TAG_GREY              
    html = f"""<div class="metric-card"><div style="font-family:'Space Grotesk'; font-size:28px; font-weight:bold; margin-bottom:5px; color:white;">{title}</div><div style="font-family:'Roboto'; font-size:16px; color:#888; margin-bottom:25px;">Total Setups: <span style="color:#fff">{metrics['total']}</span></div><div style="font-family:'Roboto'; font-size:18px; margin-bottom:12px; display:flex; align-items:center;"><span style="font-weight:500; min-width:100px;">Executed:</span><span style="color:#fff; font-weight:bold; margin-right:8px;">{metrics['exec']['count']}</span><span style="color:#888; font-size:0.9em; margin-right:15px;">({metrics['exec']['rate']:.1f}%)</span><span style="background-color:{get_wr_color(metrics['exec']['wr'])}; color:black; padding:2px 8px; border-radius:4px; font-weight:bold; font-size:0.9em;">WR: {metrics['exec']['wr']:.1f}%</span></div><div style="font-family:'Roboto'; font-size:18px; margin-bottom:12px; display:flex; align-items:center;"><span style="font-weight:500; min-width:100px;">Missed:</span><span style="color:#fff; font-weight:bold; margin-right:8px;">{metrics['miss']['count']}</span><span style="color:#888; font-size:0.9em; margin-right:15px;">({metrics['miss']['rate']:.1f}%)</span><span style="background-color:{get_wr_color(metrics['miss']['wr'])}; color:black; padding:2px 8px; border-radius:4px; font-weight:bold; font-size:0.9em;">WR: {metrics['miss']['wr']:.1f}%</span></div><div style="font-family:'Roboto'; font-size:18px; margin-bottom:12px; display:flex; align-items:center;"><span style="font-weight:500; min-width:100px;">Cancelled:</span><span style="color:#fff; font-weight:bold; margin-right:8px;">{metrics['cancel']['count']}</span><span style="margin-right:15px;"></span><span style="background-color:{get_wr_color(metrics['cancel']['wr'])}; color:black; padding:2px 8px; border-radius:4px; font-weight:bold; font-size:0.9em;">WR: {metrics['cancel']['wr']:.1f}%</span></div></div>"""
    st.markdown(html.replace('\n', ''), unsafe_allow_html=True)

def display_week_stats(df, label):
    st.markdown(f"#### Period: {label}")
    if df.empty: st.warning("No data for this period."); return
    daily_mask = df['Timeframe'].astype(str).str.lower().isin(['d', 'daily', 'd1'])
    df_daily = df[daily_mask]
    df_intraday = df[~daily_mask]
    metrics_daily = get_detailed_metrics(df_daily)
    metrics_intraday = get_detailed_metrics(df_intraday)
    c1, c2 = st.columns(2)
    with c1: render_metric_card_weekly("Daily (Swing)", metrics_daily)
    with c2: render_metric_card_weekly("Intraday (Rest)", metrics_intraday)

# -----------------------------------------------------------------------------
# 7. DATA LOADING & PROCESSING
# -----------------------------------------------------------------------------
@st.cache_data
def load_data_embedded():
    try:
        if len(CSV_DATA) < 10: return None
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
        return df
    except Exception as e:
        st.error(f"Error loading embedded data: {e}")
        return None

@st.cache_data
def calculate_results(df):
    df = df.copy()
    env_col = None
    for col in df.columns:
        if "environ" in str(col).lower() or "env" == str(col).lower():
            env_col = col
            break
    if env_col: df.rename(columns={env_col: 'ENVIRONMENT'}, inplace=True)

    for i in range(1, 10):
        if f'DD{i}' in df.columns: df[f'DD{i}'] = pd.to_numeric(df[f'DD{i}'], errors='coerce').fillna(0)
        if f'PM{i}' in df.columns: df[f'PM{i}'] = pd.to_numeric(df[f'PM{i}'], errors='coerce').fillna(0)
    
    df['SL'] = pd.to_numeric(df['SL'], errors='coerce')
    df['TP1'] = pd.to_numeric(df['TP1'], errors='coerce')

    dd_cols = [f'DD{i}' for i in range(1, 6) if f'DD{i}' in df.columns]
    pm_cols = [f'PM{i}' for i in range(1, 6) if f'PM{i}' in df.columns]
    df['Row_Max_DD'] = df[dd_cols].max(axis=1)
    df['Row_Max_PM'] = df[pm_cols].max(axis=1)

    def determine_sequential_outcome(row):
        sl = row['SL']
        tp = row['TP1']
        if pd.isna(sl) or pd.isna(tp) or sl == 0 or tp == 0: return "N/A"
        for i in range(1, 6):
            dd = row.get(f'DD{i}', 0)
            pm = row.get(f'PM{i}', 0)
            if dd >= sl: return "LOSS"
            if pm >= tp: return "WIN"
            if dd == 0 and pm == 0: break
        return "Running/BE" 

    df['Outcome'] = df.apply(determine_sequential_outcome, axis=1)
    df['PnL_Points'] = df['Outcome'].apply(lambda x: 1.0 if x == 'WIN' else (-1.0 if x == 'LOSS' else 0.0))
    
    if 'TREND' in df.columns: df['TREND'] = df['TREND'].astype(str).str.lower().str.strip()
    if 'BREACH' in df.columns: df['BREACH'] = df['BREACH'].fillna('No').apply(lambda x: 'Yes' if str(x).lower() == 'x' else ('No' if x == 'No' else str(x)))

    ema1_col = 'EMA 1 (écrire la plus longue en premier)'
    ema2_col = 'EMA 2 (si EMA 1 renseigné : écrire la plus courte)'
    def count_emas(row):
        count = 0
        if ema1_col in row and pd.notna(row[ema1_col]): count += 1
        if ema2_col in row and pd.notna(row[ema2_col]): count += 1
        return str(count) 
    df['EMA_Count'] = df.apply(count_emas, axis=1)

    set_cols_map = {'KL': 'KL', 'FIB 1': 'Fib', 'TL (2/3/4/BR)': 'TL', 'BREACH': 'Breach', ema1_col: 'EMA1', ema2_col: 'EMA2'}
    def create_set_signature(row):
        elements = []
        for col_name, display_name in set_cols_map.items():
            if col_name in row:
                val = row[col_name]
                if pd.notna(val) and str(val).strip() != '' and str(val).lower() != 'nan' and str(val) != '0':
                    elements.append(str(val))
        if not elements: return "No Confluences"
        return " + ".join(elements)

    df['Confluence_Set'] = df.apply(create_set_signature, axis=1)
    return df

# -----------------------------------------------------------------------------
# 8. PAGES
# -----------------------------------------------------------------------------
def page_dashboard(df_processed):
    st.sidebar.header("Filters")
    if not df_processed.empty and 'Year' in df_processed.columns:
        available_years = sorted(df_processed['Year'].dropna().unique().astype(int).tolist(), reverse=True)
        year_options = ["All Time"] + available_years
        selected_year_filter = st.sidebar.radio("Select Year", year_options)
    else: selected_year_filter = "All Time"

    pairs = ['All'] + sorted(df_processed['PAIR'].unique().tolist())
    selected_pair = st.sidebar.selectbox("Select Pair", pairs)
    
    def render_tradingview_chart(pair):
        symbol_map = {'GOLD':'OANDA:XAUUSD','SILVER':'OANDA:XAGUSD','US30':'BLACKBULL:US30','NAS100':'BLACKBULL:US100','DAX':'BLACKBULL:DE30','BTCUSD':'COINBASE:BTCUSD'}
        tv_symbol = symbol_map.get(pair, f"FX:{pair}")
        html_code = f"""<div class="tradingview-widget-container"><div id="tradingview_chart"></div><script type="text/javascript" src="https://s3.tradingview.com/tv.js"></script><script type="text/javascript">new TradingView.widget({{"width": "100%","height": 400,"symbol": "{tv_symbol}","interval": "D","timezone": "Etc/UTC","theme": "dark","style": "1","locale": "en","toolbar_bg": "#f1f3f6","enable_publishing": false,"allow_symbol_change": true,"container_id": "tradingview_chart"}});</script></div>"""
        components.html(html_code, height=400)

    if selected_pair != 'All':
        with st.expander(f"Open Live Chart for {selected_pair}", expanded=False): render_tradingview_chart(selected_pair)

    tfs = ['All'] + sorted(df_processed['Timeframe'].astype(str).unique().tolist())
    selected_tf = st.sidebar.selectbox("Select Timeframe", tfs)
    exec_options = ['All'] + sorted([x for x in df_processed['EXECUTION'].unique() if x != 'nan'])
    selected_exec = st.sidebar.selectbox("Select Execution Status", exec_options)
    
    if selected_year_filter == "All Time": mask = pd.Series([True] * len(df_processed), index=df_processed.index)
    else: mask = df_processed['Year'] == int(selected_year_filter)

    if selected_pair != 'All': mask = mask & (df_processed['PAIR'] == selected_pair)
    if selected_tf != 'All': mask = mask & (df_processed['Timeframe'] == selected_tf)
    if selected_exec != 'All': mask = mask & (df_processed['EXECUTION'] == selected_exec)
    
    df_filtered = df_processed[mask]
    st.sidebar.divider()
    min_trades_threshold = st.sidebar.number_input("Min Trades Threshold", min_value=1, value=15, step=1)

    total_trades = len(df_filtered)
    valid_outcomes = df_filtered[df_filtered['Outcome'].isin(['WIN', 'LOSS'])]
    win_trades = len(valid_outcomes[valid_outcomes['Outcome'] == 'WIN'])
    loss_trades = len(valid_outcomes[valid_outcomes['Outcome'] == 'LOSS'])
    win_rate = (win_trades / len(valid_outcomes) * 100) if len(valid_outcomes) > 0 else 0

    def card_html(label, value, color=COLOR_TEXT_MAIN):
        return f"""<div class="metric-card" style="text-align:center;"><h3>{label}</h3><div class="metric-val" style="color: {color};">{value}</div></div>"""
    
    # --- CHANGED: NEW LAYOUT ---
    
    # 2 Main Columns: Widget Area (Left, 2/3) | Metrics (Right, 1/3)
    main_col1, main_col2 = st.columns([2, 1])
    
    # LEFT COLUMN: SPLIT INTERNALLY 1/3 LIST, 2/3 HEATMAP
    with main_col1:
        # Create sub-columns [1, 2] ratio
        sub_c1, sub_c2 = st.columns([1, 2])
        
        with sub_c1:
            # 1/3: Market List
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
                  "showFloatingTooltip": false,
                  "width": "100%",
                  "height": "340",
                  "tabs": [
                    {
                      "title": "Watchlist",
                      "symbols": [
                        { "s": "TVC:GOLD", "d": "GOLD" },
                        { "s": "OANDA:XAUUSD", "d": "XAUUSD" },
                        { "s": "OANDA:XAGUSD", "d": "XAGUSD" },
                        { "s": "FX:GBPAUD", "d": "GBPAUD" },
                        { "s": "FX:GBPCAD", "d": "GBPCAD" },
                        { "s": "FX:GBPCHF", "d": "GBPCHF" },
                        { "s": "FX:GBPJPY", "d": "GBPJPY" },
                        { "s": "FX:GBPNZD", "d": "GBPNZD" },
                        { "s": "FX:GBPUSD", "d": "GBPUSD" },
                        { "s": "FX:EURAUD", "d": "EURAUD" },
                        { "s": "FX:EURCAD", "d": "EURCAD" },
                        { "s": "FX:EURCHF", "d": "EURCHF" },
                        { "s": "FX:EURGBP", "d": "EURGBP" },
                        { "s": "FX:EURJPY", "d": "EURJPY" },
                        { "s": "FX:EURNZD", "d": "EURNZD" },
                        { "s": "FX:EURUSD", "d": "EURUSD" },
                        { "s": "FX:USDCAD", "d": "USDCAD" },
                        { "s": "FX:USDCHF", "d": "USDCHF" },
                        { "s": "FX:USDJPY", "d": "USDJPY" },
                        { "s": "FX:USDTRY", "d": "USDTRY" },
                        { "s": "FX:USDZAR", "d": "USDZAR" },
                        { "s": "FX:AUDCAD", "d": "AUDCAD" },
                        { "s": "FX:AUDCHF", "d": "AUDCHF" },
                        { "s": "FX:AUDJPY", "d": "AUDJPY" },
                        { "s": "FX:AUDNZD", "d": "AUDNZD" },
                        { "s": "FX:AUDUSD", "d": "AUDUSD" },
                        { "s": "FX:NZDCAD", "d": "NZDCAD" },
                        { "s": "FX:NZDJPY", "d": "NZDJPY" },
                        { "s": "FX:NZDUSD", "d": "NZDUSD" },
                        { "s": "TVC:DXY", "d": "DXY" },
                        { "s": "OANDA:JP225", "d": "J225" },
                        { "s": "FX:NZDCHF", "d": "NZDCHF" },
                        { "s": "FOREXCOM:NSXUSD", "d": "US100" },
                        { "s": "FOREXCOM:DJI", "d": "US30" },
                        { "s": "FOREXCOM:SPXUSD", "d": "US500" },
                        { "s": "OANDA:XAUUSD", "d": "XAUUSD" },
                        { "s": "TVC:USOIL", "d": "XTIUSD" },
                        { "s": "NASDAQ:AAPL", "d": "AAPL" },
                        { "s": "EURONEXT:AIR", "d": "AIR" },
                        { "s": "NASDAQ:AMD", "d": "AMD" },
                        { "s": "NASDAQ:AMZN", "d": "AMZN" }
                      ]
                    }
                  ]
                }
                  </script>
                </div>
                """,
                height=340,
            )

        with sub_c2:
            # 2/3: Heatmap
            components.html(
                """
                <div class="tradingview-widget-container">
                  <div class="tradingview-widget-container__widget"></div>
                  <script type="text/javascript" src="https://s3.tradingview.com/external-embedding/embed-widget-forex-heat-map.js" async>
                  {
                  "width": "100%",
                  "height": 340,
                  "currencies": ["EUR", "USD", "JPY", "GBP", "AUD", "CAD", "NZD", "CHF"],
                  "isTransparent": true,
                  "colorTheme": "dark",
                  "locale": "en"
                }
                  </script>
                </div>
                """,
                height=340
            )

    # RIGHT COLUMN: METRICS
    with main_col2:
        # Stacked Metric Cards (2x2)
        row1_1, row1_2 = st.columns(2)
        with row1_1: st.markdown(card_html("Total Trades", total_trades), unsafe_allow_html=True)
        with row1_2: st.markdown(card_html("Win Rate", f"{win_rate:.1f}%", color=COLOR_ACCENT_GREEN if win_rate >=50 else COLOR_ACCENT_RED), unsafe_allow_html=True)
        
        row2_1, row2_2 = st.columns(2)
        with row2_1: st.markdown(card_html("Wins", win_trades, color=COLOR_ACCENT_GREEN), unsafe_allow_html=True)
        with row2_2: st.markdown(card_html("Losses", loss_trades, color=COLOR_ACCENT_RED), unsafe_allow_html=True)
    # ----------------------------

    if st.session_state.drilldown_filters is not None: show_drilldown(df_filtered)

    st.divider()
    col_left, col_right = st.columns([2, 1])
    with col_left:
        st.markdown("### Equity Curve")
        df_equity = df_filtered[df_filtered['Outcome'].isin(['WIN', 'LOSS', 'Running/BE'])].copy()
        if not df_equity.empty:
            df_equity = df_equity.sort_values('DATE')
            if selected_tf == 'All':
                def cat_tf(tf):
                    s = str(tf).lower()
                    if s in ['d', 'daily', 'd1']: return 'Daily (Swing)'
                    return 'Intraday'
                df_equity['Type'] = df_equity['Timeframe'].apply(cat_tf)
                df_equity['Cumulative_PnL'] = df_equity.groupby('Type')['PnL_Points'].cumsum()
                color_arg = 'Type'
                color_map = {'Daily (Swing)': '#818CF8', 'Intraday': '#FBBF24'} 
            else:
                df_equity['Cumulative_PnL'] = df_equity['PnL_Points'].cumsum()
                color_arg = None
                color_map = None
            fig_eq = px.line(df_equity, x='DATE', y='Cumulative_PnL', color=color_arg, markers=False, custom_data=['DATE'], color_discrete_map=color_map)
            fig_eq = update_fig_layout(fig_eq)
            if color_arg is None: fig_eq.update_traces(line_color=COLOR_ACCENT_GREEN)
            fig_eq.update_yaxes(fixedrange=False, autorange=True) 
            fig_eq.update_xaxes(fixedrange=False) 
            fig_eq.update_layout(xaxis_title=None, title_x=0.5, dragmode='pan', legend_title=None)
            config = {'scrollZoom': True} 
            event_eq = st.plotly_chart(fig_eq, use_container_width=True, on_select="rerun", selection_mode="points", key=f"eq_{st.session_state.key_eq}", config=config)
            if event_eq and event_eq.selection['points']:
                clicked_date = event_eq.selection['points'][0]['customdata'][0]
                st.session_state.drilldown_filters = {'col': 'DATE', 'val': clicked_date, 'outcome': None} 
                st.session_state.key_eq += 1
                st.rerun()

    with col_right:
        st.markdown("### Outcome Distribution")
        if not df_filtered.empty:
            fig_pie = px.pie(df_filtered, names='Outcome', hole=0.5, color='Outcome', color_discrete_map=COLOR_MAP)
            fig_pie = update_fig_layout(fig_pie)
            event_pie = st.plotly_chart(fig_pie, use_container_width=True, on_select="rerun", key=f"pie_{st.session_state.key_pie}")
            if event_pie and event_pie.selection['points']:
                clicked_outcome = event_pie.selection['points'][0]['label']
                st.session_state.drilldown_filters = {'col': 'Outcome', 'val': clicked_outcome, 'outcome': clicked_outcome}
                st.session_state.key_pie += 1
                st.rerun()

    st.divider()
    row2_col1, row2_col2 = st.columns(2)
    with row2_col1:
        st.markdown("### Results by Day")
        day_data = df_filtered[df_filtered['Outcome'].isin(['WIN', 'LOSS'])].copy()
        if not day_data.empty:
            day_counts = day_data.groupby(['DayOfWeek', 'Outcome']).size().reset_index(name='Count')
            week_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            fig_day = px.bar(day_counts, x='DayOfWeek', y='Count', color='Outcome', barmode='group', category_orders={'DayOfWeek': week_order}, color_discrete_map=COLOR_MAP, custom_data=['DayOfWeek', 'Outcome'])
            fig_day = update_fig_layout(fig_day)
            fig_day.update_layout(xaxis_title=None, showlegend=False)
            event_day = st.plotly_chart(fig_day, use_container_width=True, on_select="rerun", key=f"day_{st.session_state.key_day}")
            if event_day and event_day.selection['points']:
                sel_day = event_day.selection['points'][0]['customdata'][0]
                sel_outcome = event_day.selection['points'][0]['customdata'][1]
                st.session_state.drilldown_filters = {'col': 'DayOfWeek', 'val': sel_day, 'outcome': sel_outcome}
                st.session_state.key_day += 1
                st.rerun()
    with row2_col2:
        st.markdown("### Results by Week of Month")
        week_data = df_filtered[df_filtered['Outcome'].isin(['WIN', 'LOSS'])].copy()
        if not week_data.empty:
            week_counts = week_data.groupby(['WeekOfMonth', 'Outcome']).size().reset_index(name='Count')
            week_order_list = ['Week 1', 'Week 2', 'Week 3', 'Week 4', 'Week 5']
            fig_week = px.bar(week_counts, x='WeekOfMonth', y='Count', color='Outcome', barmode='group', category_orders={'WeekOfMonth': week_order_list}, color_discrete_map=COLOR_MAP, custom_data=['WeekOfMonth', 'Outcome'])
            fig_week = update_fig_layout(fig_week)
            fig_week.update_layout(xaxis_title=None)
            event_week = st.plotly_chart(fig_week, use_container_width=True, on_select="rerun", key=f"week_{st.session_state.key_week}")
            if event_week and event_week.selection['points']:
                sel_week = event_week.selection['points'][0]['customdata'][0]
                sel_outcome = event_week.selection['points'][0]['customdata'][1]
                st.session_state.drilldown_filters = {'col': 'WeekOfMonth', 'val': sel_week, 'outcome': sel_outcome}
                st.session_state.key_week += 1
                st.rerun()

    st.divider()
    calc_df = df_filtered.copy()
    if 'Confluence_Set' in calc_df.columns and not calc_df.empty:
        set_stats = calc_df.groupby('Confluence_Set').agg(Total=('Outcome', 'count'), Wins=('Outcome', lambda x: (x == 'WIN').sum())).reset_index()
        set_stats['WinRate'] = (set_stats['Wins'] / set_stats['Total']) * 100
        set_stats = set_stats[set_stats['Total'] >= min_trades_threshold]
        set_stats['Label'] = set_stats.apply(lambda x: f"{x['WinRate']:.1f}% (n={x['Total']})", axis=1)
        row3_col1, row3_col2 = st.columns(2)
        if not set_stats.empty:
            top_5_best = set_stats.sort_values(by=['WinRate', 'Total'], ascending=[False, False]).head(5)
            top_5_worst = set_stats.sort_values(by=['WinRate', 'Total'], ascending=[True, False]).head(5)
            with row3_col1:
                st.markdown("### Top 5 Sets")
                fig_best = px.bar(top_5_best, x='WinRate', y='Confluence_Set', orientation='h', text='Label', color_discrete_sequence=[COLOR_ACCENT_GREEN], custom_data=['Confluence_Set'])
                fig_best = update_fig_layout(fig_best)
                fig_best.update_layout(yaxis={'categoryorder':'total ascending'}, title=f"Min {min_trades_threshold} Trades")
                event_best = st.plotly_chart(fig_best, use_container_width=True, on_select="rerun", key=f"best_{st.session_state.key_best_set}")
                if event_best and event_best.selection['points']:
                    sel_set = event_best.selection['points'][0]['customdata'][0]
                    st.session_state.drilldown_filters = {'col': 'temp_set', 'val': sel_set, 'outcome': 'WIN'}
                    st.session_state.key_best_set += 1
                    st.rerun()
            with row3_col2:
                st.markdown("### Top 5 Worst Sets")
                fig_worst = px.bar(top_5_worst, x='WinRate', y='Confluence_Set', orientation='h', text='Label', color_discrete_sequence=[COLOR_ACCENT_RED], custom_data=['Confluence_Set'])
                fig_worst = update_fig_layout(fig_worst)
                fig_worst.update_layout(yaxis={'categoryorder':'total descending'}, title=f"Min {min_trades_threshold} Trades")
                event_worst = st.plotly_chart(fig_worst, use_container_width=True, on_select="rerun", key=f"worst_{st.session_state.key_worst_set}")
                if event_worst and event_worst.selection['points']:
                    sel_set = event_worst.selection['points'][0]['customdata'][0]
                    st.session_state.drilldown_filters = {'col': 'temp_set', 'val': sel_set, 'outcome': 'LOSS'}
                    st.session_state.key_worst_set += 1
                    st.rerun()
    st.divider()
    # MODIFIED: Adjusted column ratio to 1:2 and increased height by 50% (220px -> 330px)
    col_seq, col_env = st.columns([1, 2])
    with col_seq:
        st.markdown("### Trade Sequence") 
        df_barcode = df_filtered[df_filtered['Outcome'].isin(['WIN', 'LOSS'])].copy()
        if not df_barcode.empty:
            df_barcode = df_barcode.sort_values('DATE') 
            df_barcode['Trade_Sequence'] = range(len(df_barcode))
            df_barcode['Const'] = 1 
            fig_barcode = px.bar(df_barcode, x='Trade_Sequence', y='Const', color='Outcome', color_discrete_map=COLOR_MAP, custom_data=['DATE', 'PAIR', 'Outcome'])
            fig_barcode.update_traces(marker_line_width=0, hovertemplate="<b>%{customdata[1]}</b><br>Date: %{customdata[0]|%Y-%m-%d}<br>Result: %{customdata[2]}<extra></extra>")
            fig_barcode.update_layout(height=330, margin=dict(l=0, r=0, t=10, b=10), showlegend=False, xaxis=dict(showgrid=False, visible=False), yaxis=dict(showgrid=False, visible=False, range=[0, 1]), bargap=0.05, plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig_barcode, use_container_width=True, config={'displayModeBar': False})
        else: st.info("No closed trades.")
    with col_env:
        st.markdown("### Environment Performance")
        if 'ENVIRONMENT' in df_filtered.columns:
            env_data = df_filtered[df_filtered['Outcome'].isin(['WIN', 'LOSS'])].copy()
            if not env_data.empty:
                env_stats = env_data.groupby(['ENVIRONMENT', 'Outcome']).size().reset_index(name='Count')
                fig_env = px.bar(env_stats, y='ENVIRONMENT', x='Count', color='Outcome', orientation='h', text='Count', color_discrete_map=COLOR_MAP)
                fig_env.update_traces(textposition='inside', insidetextanchor='middle', texttemplate='<b>%{text}</b>', textfont=dict(color='white', family='Roboto', size=14))
                fig_env.update_layout(height=330, margin=dict(l=0, r=0, t=10, b=10), showlegend=False, xaxis=dict(showgrid=False, visible=False), yaxis=dict(showgrid=False, color='#ccc', tickfont=dict(size=14)), plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', barmode='stack')
                st.plotly_chart(fig_env, use_container_width=True, config={'displayModeBar': False})
            else: st.info("No data.")
        else: st.info("No 'Environment' column found.")
    st.divider()
    st.markdown("<h3 style='text-align: center'>Currency Performance</h3>", unsafe_allow_html=True)
    if not df_filtered.empty:
        currencies = ['USD', 'EUR', 'GBP', 'JPY', 'AUD', 'CAD', 'CHF', 'NZD', 'XAU', 'BTC']
        valid_currencies = []
        for curr in currencies:
            if curr == 'XAU': 
                pattern = 'XAU|GOLD' 
                label_txt = 'XAU & Gold'
            else: 
                pattern = curr
                label_txt = curr
            subset = df_filtered[df_filtered['PAIR'].astype(str).str.contains(pattern, case=False, na=False, regex=True)]
            if not subset.empty: valid_currencies.append((label_txt, subset, pattern))
        
        db_data = []
        for label, subset, pattern in valid_currencies:
            wins = subset[subset['Outcome'] == 'WIN']
            losses = subset[subset['Outcome'] == 'LOSS']
            avg_win_pm = wins['PM1'].mean() if not wins.empty else 0
            avg_loss_dd = losses['DD1'].mean() if not losses.empty else 0
            db_data.append({'Currency': label, 'Avg_Win_PM': avg_win_pm, 'Avg_Loss_DD': avg_loss_dd, 'Spread': avg_win_pm - avg_loss_dd})
        
        df_db = pd.DataFrame(db_data)
        if not df_db.empty:
            df_db = df_db.sort_values('Spread', ascending=True) 
            fig_db = go.Figure()
            for i, row in df_db.iterrows():
                fig_db.add_trace(go.Scatter(x=[row['Avg_Loss_DD'], row['Avg_Win_PM']], y=[row['Currency'], row['Currency']], mode='lines', line=dict(color='#555', width=2), showlegend=False, hoverinfo='skip'))
            fig_db.add_trace(go.Scatter(x=df_db['Avg_Loss_DD'], y=df_db['Currency'], mode='markers', marker=dict(color=COLOR_ACCENT_RED, size=12), name='Avg Loss Risk (DD)', hovertemplate="<b>%{y}</b><br>Avg Risk: %{x:.1f} pips<extra></extra>"))
            fig_db.add_trace(go.Scatter(x=df_db['Avg_Win_PM'], y=df_db['Currency'], mode='markers', marker=dict(color=COLOR_ACCENT_GREEN, size=12), name='Avg Win Reward (PM)', hovertemplate="<b>%{y}</b><br>Avg Reward: %{x:.1f} pips<extra></extra>"))
            fig_db.update_layout(title=dict(text="Risk vs. Reward Profile (Avg DD vs Avg PM)", font=dict(family="Space Grotesk", size=16, color="#ccc")), plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color=COLOR_TEXT_MAIN, family="Roboto"), xaxis=dict(showgrid=True, gridcolor='#444', zeroline=False, title="Pips"), yaxis=dict(showgrid=False, zeroline=False, type='category'), height=400 + (len(df_db) * 20), margin=dict(l=0, r=0, t=40, b=20), legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
            st.plotly_chart(fig_db, use_container_width=True)

        table_html = """<div class="table-container"><table class="currency-table"><thead><tr><th style="background-color:transparent; border:none;"></th><th colspan="4" class="zone-title win-zone" style="color:#9AC8C1; background-color:#383838 !important; z-index:100; position:relative;">WINNING TRADES</th><th colspan="4" class="zone-title loss-zone" style="color:#F76C6C; background-color:#383838 !important; z-index:100; position:relative;">LOSING TRADES</th></tr><tr><th class="zone-header" style="width:12%; color:#ccc; background-color:#383838 !important; z-index:100;">GROUP</th><th class="zone-header" style="background-color:#383838 !important; z-index:100;">Avg DD1</th><th class="zone-header" style="background-color:#383838 !important; z-index:100;">Avg PM1</th><th class="zone-header" style="background-color:#383838 !important; z-index:100;">Med PM1</th><th class="zone-header" style="background-color:#383838 !important; z-index:100;">Med MaxDD</th><th class="zone-header" style="background-color:#383838 !important; z-index:100;">Avg DD1</th><th class="zone-header" style="background-color:#383838 !important; z-index:100;">Avg PM1</th><th class="zone-header" style="background-color:#383838 !important; z-index:100;">Med PM1</th><th class="zone-header" style="background-color:#383838 !important; z-index:100;">Med MaxDD</th></tr></thead><tbody>"""
        for label, subset, pattern in valid_currencies:
            wins = subset[subset['Outcome'] == 'WIN']
            losses = subset[subset['Outcome'] == 'LOSS']
            w_avg_dd1 = round_dd(wins['DD1'].mean()) if not wins.empty else 0.0
            w_avg_pm1 = round_pm(wins['PM1'].mean()) if not wins.empty else 0.0
            w_med_pm1 = round_pm(wins['PM1'].median()) if not wins.empty else 0.0
            w_med_max_dd = round_dd(wins['Row_Max_DD'].median()) if not wins.empty else 0.0
            l_avg_dd1 = round_dd(losses['DD1'].mean()) if not losses.empty else 0.0
            l_avg_pm1 = round_pm(losses['PM1'].mean()) if not losses.empty else 0.0
            l_med_pm1 = round_pm(losses['PM1'].median()) if not losses.empty else 0.0
            l_med_max_dd = round_dd(losses['Row_Max_DD'].median()) if not losses.empty else 0.0
            
            table_html += f"""<tr><td class="group-cell">{label} <span style="font-size:0.8em; color:#777;">({len(subset)})</span></td><td class="stat-cell win-zone">{w_avg_dd1}</td><td class="stat-cell win-zone">{w_avg_pm1}</td><td class="stat-cell win-zone" style="color:{COLOR_ACCENT_GREEN}; font-weight:bold;">{w_med_pm1}</td><td class="stat-cell win-zone" style="color:{COLOR_ACCENT_GREEN}; font-weight:bold;">{w_med_max_dd}</td><td class="stat-cell loss-zone">{l_avg_dd1}</td><td class="stat-cell loss-zone">{l_avg_pm1}</td><td class="stat-cell loss-zone" style="color:{COLOR_ACCENT_RED}; font-weight:bold;">{l_med_pm1}</td><td class="stat-cell loss-zone" style="color:{COLOR_ACCENT_RED}; font-weight:bold;">{l_med_max_dd}</td></tr>"""
        table_html += "</tbody></table></div>"
        st.markdown(table_html.replace('\n', ''), unsafe_allow_html=True)

    st.divider()
    with st.expander("Click to view raw data", expanded=False): st.dataframe(df_filtered)

def page_weekly_reports(df_processed):
    st.header("Weekly Reports")
    tab1, tab2, tab3 = st.tabs(["Performance Analysis", "Economic Calendar", "Fundamental News"])
    with tab1:
        all_years = sorted(df_processed['Year'].dropna().unique().astype(int).tolist())
        years_options = ["All History"] + [str(y) for y in all_years]
        focus_year = st.radio("Focus Year:", years_options, horizontal=True)
        if focus_year == "All History": available_weeks = sorted(df_processed['WeekISO'].unique().tolist())
        else:
            df_year = df_processed[df_processed['Year'] == int(focus_year)]
            available_weeks = sorted(df_year['WeekISO'].unique().tolist())
        if not available_weeks: st.info("No weekly data available."); return
        slider_key = f"slider_{focus_year}_{len(available_weeks)}"
        start_week, end_week = st.select_slider("Select Week Range:", options=available_weeks, value=(available_weeks[-1], available_weeks[-1]), key=slider_key)
        all_weeks_global = sorted(df_processed['WeekISO'].unique().tolist())
        start_idx = all_weeks_global.index(start_week)
        end_idx = all_weeks_global.index(end_week)
        period_len = end_idx - start_idx + 1
        prev_end_idx = start_idx - 1
        prev_start_idx = prev_end_idx - period_len + 1
        prev_period_label = None
        if prev_start_idx >= 0: prev_period_label = f"{all_weeks_global[prev_start_idx]} to {all_weeks_global[prev_end_idx]}"
        current_period_label = f"{start_week} to {end_week}" if start_week != end_week else start_week
        st.divider()
        view_option = st.radio("Compare View:", [f"Selected: {current_period_label}", f"Previous: {prev_period_label}" if prev_period_label else "No Previous Period"], horizontal=True)
        if "Selected" in view_option:
            df_view = df_processed[(df_processed['WeekISO'] >= start_week) & (df_processed['WeekISO'] <= end_week)]
            label = current_period_label
        else:
            if not prev_period_label: st.warning("No previous period available."); return
            p_start = all_weeks_global[prev_start_idx]
            p_end = all_weeks_global[prev_end_idx]
            df_view = df_processed[(df_processed['WeekISO'] >= p_start) & (df_processed['WeekISO'] <= p_end)]
            label = prev_period_label
        display_week_stats(df_view, label)
        with st.expander(f"View Trades for {label}"): st.dataframe(df_view)
            
    with tab2:
        st.markdown("### Global Economic Events")
        calendar_html = """<div class="tradingview-widget-container"><div class="tradingview-widget-container__widget"></div><script type="text/javascript" src="https://s3.tradingview.com/external-embedding/embed-widget-events.js" async>{ "width": "100%", "height": "600", "colorTheme": "dark", "isTransparent": true, "locale": "en", "importanceFilter": "-1,0,1", "currencyFilter": "USD,EUR,GBP,JPY,AUD,CAD" }</script></div>"""
        components.html(calendar_html, height=600, scrolling=True)
        
    with tab3:
        try:
            news_data = fetch_rss_feeds()
            if not news_data: st.warning("Unable to fetch news feeds.")
            else:
                cols = st.columns(len(news_data))
                for idx, (source_name, items) in enumerate(news_data.items()):
                    with cols[idx]:
                        st.markdown(f"#### {source_name}")
                        for item in items:
                            if item['image']:
                                fit_mode = "contain" if item['image'] in LOGO_MAP.values() else "cover"
                                img_html = f"""<div class="news-img-box"><img src="{item['image']}" style="width:100%; height:100%; object-fit:{fit_mode};"></div>"""
                            else: img_html = f"""<div class="news-img-box" style="color:#888; font-size:24px;">📰</div>"""
                            st.markdown(f"""<div class="news-card">{img_html}<div class="news-content"><a href="{item['link']}" target="_blank" class="news-title">{item['title']}</a><div class="news-meta">{item['published']}</div></div></div>""", unsafe_allow_html=True)
        except Exception as e: st.error(f"Error loading news: {e}")

def page_pending_orders(df_processed):
    st.header("⚡ Pending Orders")
    
    # --- SIDEBAR SETTINGS ---
    with st.sidebar:
        st.divider()
        st.subheader("Alert Settings")
        u = st.text_input("Gmail", value="muziotti.tino@gmail.com")
        p = st.text_input("App Password", type="password", value="owwt oayl cjok ojpo")
        r = st.text_input("Receivers", value="lilian.pougneaud@gmail.com, muziotti.tino@gmail.com, krnos13@gmail.com")
        
        active = st.checkbox("Monitor Active", value=st.session_state.get('mon', False))
        st.session_state['mon'] = active
        monitor.update_settings(u, p, r, active)
        if active: st.success("Running 🟢")
        else: st.warning("Stopped 🔴")

    # --- ADD ORDER FORM ---
    with st.expander("➕ Add New Order", expanded=True):
        c1, c2, c3, c4 = st.columns(4)
        defaults = ['EURUSD','GBPUSD','USDJPY','XAUUSD','US30','NAS100','BTCUSD']
        if df_processed is not None and not df_processed.empty: 
            defaults = sorted(list(set(defaults + df_processed['PAIR'].unique().tolist())))
        asset = c1.selectbox("Asset", defaults)
        direction = c2.selectbox("Direction", ["BUY", "SELL"])
        entry = c3.number_input("Entry Price", format="%.5f")
        trader = c4.text_input("Trader", "Tino")
        
        c5, c6, c7 = st.columns(3)
        sl = c5.number_input("Stop Loss", format="%.5f")
        tp = c6.number_input("Take Profit", format="%.5f")
        note = c7.text_input("Note / Screenshot URL")
        
        if st.button("Add Order", use_container_width=True):
            monitor.add_order(asset, direction, entry, sl, tp, trader, note)
            st.success(f"Added {asset}")
            st.rerun()

    # --- WATCHLIST ---
    st.subheader("Active Watchlist")
    st.caption("Distances update every 30s. Click Refresh to fetch latest data.")
    if st.button("🔄 Refresh Data"): st.rerun()
    
    orders = monitor.get_orders()
    
    if not orders.empty:
        # Table Header
        h1, h2, h3, h4, h5, h6, h7, h8, h9 = st.columns([1.5, 1, 1.2, 1.2, 1.2, 1.2, 1.2, 2, 0.5])
        h1.markdown("**Asset**")
        h2.markdown("**Side**")
        h3.markdown("**Entry**")
        h4.markdown("**SL**") 
        h5.markdown("**TP**")
        h6.markdown("**Distance**")
        h7.markdown("**Status**")
        h8.markdown("**Note**")
        h9.markdown("**Del**")
        st.divider()
        
        for idx, row in orders.iterrows():
            # Smart Formatting: 1 decimal for Indices/Crypto (Val > 500), 5 for Forex
            def smart_fmt(val): return f"{val:.1f}" if val > 500 else f"{val:.5f}"
            
            c1, c2, c3, c4, c5, c6, c7, c8, c9 = st.columns([1.5, 1, 1.2, 1.2, 1.2, 1.2, 1.2, 2, 0.5])
            
            with c1: st.markdown(f"**{row['Asset']}**")
            with c2: st.markdown(f"<span style='color:{'#9AC8C1' if row['Direction']=='BUY' else '#F76C6C'}'>{row['Direction']}</span>", unsafe_allow_html=True)
            with c3: st.markdown(smart_fmt(row['Entry']))
            with c4: st.markdown(smart_fmt(row['SL']))
            with c5: st.markdown(smart_fmt(row['TP']))
            with c6: st.markdown(f"**{row['Distance']:.1f}**") # Strictly 0.1 per request
            
            # Status Color
            is_alert = row['Status'] == 'Alert Sent'
            stat_color = '#F76C6C' if is_alert else '#9AC8C1'
            stat_icon = "🚨" if is_alert else "🟢"
            with c7: st.markdown(f"<span style='color:{stat_color}; font-weight:bold'>{stat_icon} {row['Status']}</span>", unsafe_allow_html=True)
            
            # Note/Image
            with c8:
                note_txt = str(row['Note']) if pd.notna(row['Note']) else ""
                if "http" in note_txt: st.markdown(f"[📷 View Image]({note_txt})")
                elif note_txt: st.caption(note_txt)
                else: st.write("-")
            
            # Delete Button
            with c9:
                if st.button("🗑️", key=f"del_{row['id']}"):
                    monitor.delete_order(row['id'])
                    st.rerun()
            
            st.markdown("<hr style='margin: 2px 0; opacity: 0.1;'>", unsafe_allow_html=True)
            
    else: st.info("No active orders.")
    
    # Email Preview
    with st.expander("📧 Alert Design Preview"):
        dummy_html = generate_alert_html("EURUSD", "BUY", "1.08500", "1.08200", "1.07500", "1.10000", "Tino", "5.0", "https://s3.tradingview.com/snapshots/a/abcd.png")
        components.html(dummy_html, height=500, scrolling=True)

# -----------------------------------------------------------------------------
# 9. MAIN APP ROUTING
# -----------------------------------------------------------------------------
def main():
    st.title("📊 Evolutive Trading Dashboard")
    st.markdown("Trading Data Loaded Automatically (Mobile Mode)")
    
    # Auto-load data instead of waiting for upload
    df_raw = load_data_embedded()
    
    if df_raw is not None:
        df_processed = calculate_results(df_raw)

        if 'last_page' not in st.session_state: st.session_state.last_page = "Dashboard"
        
        # --- SIDEBAR NAVIGATION ---
        page = st.sidebar.radio("Navigate", ["Dashboard", "Weekly Reports", "Pending Orders"])
        
        if page != st.session_state.last_page:
            st.session_state.drilldown_filters = None 
            st.session_state.last_page = page
            st.rerun()
            
        if page == "Dashboard": page_dashboard(df_processed)
        elif page == "Weekly Reports": page_weekly_reports(df_processed)
        elif page == "Pending Orders": page_pending_orders(df_processed)

    else:
        st.error("⚠️ Failed to load embedded data. Please check CSV_DATA format.")

if __name__ == "__main__":
    main()
