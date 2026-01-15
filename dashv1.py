import streamlit as st
import pandas as pd
import plotly.express as px
import streamlit.components.v1 as components

# -----------------------------------------------------------------------------
# 1. PAGE CONFIGURATION & CUSTOM FONTS
# -----------------------------------------------------------------------------
st.set_page_config(page_title="Trading Journal Dashboard", layout="wide")

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700&family=Space+Grotesk:wght@600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Roboto', sans-serif;
    }
    
    h1, h2, h3 {
        font-family: 'Space Grotesk', sans-serif !important;
    }
    
    /* CARD STYLING */
    .metric-card {
        background-color: #ffffff;
        border-radius: 12px;
        padding: 24px;
        margin: 15px 0;
        color: #0e1117 !important;
        border: 1px solid #e0e0e0;
        border-left: 5px solid #4F46E5; /* Indigo accent border */
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    
    /* Hover Effect */
    .metric-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 10px 20px rgba(0,0,0,0.1);
    }
    
    /* Dark mode override */
    [data-testid="stAppViewContainer"] .metric-card {
        background-color: #1e1e1e;
        color: #ffffff !important;
        border: 1px solid #333;
        border-left: 5px solid #6366f1;
    }
    [data-testid="stAppViewContainer"] .metric-card h3 {
        color: #ffffff !important;
        border-bottom-color: #444;
    }
    [data-testid="stAppViewContainer"] .metric-row {
        color: #ddd;
        border-bottom-color: #444;
    }
    [data-testid="stAppViewContainer"] .metric-val {
        color: #fff;
    }

    .metric-card h3 {
        color: #111827 !important;
        margin-top: 0;
        font-size: 1.3rem;
        font-weight: 700;
        border-bottom: 2px solid #f3f4f6;
        padding-bottom: 12px;
        margin-bottom: 18px;
        letter-spacing: -0.5px;
    }
    
    .metric-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 12px;
        font-size: 15px;
        color: #4b5563;
        border-bottom: 1px solid #f3f4f6;
        padding-bottom: 8px;
    }
    
    .metric-row:last-child {
        border-bottom: none;
    }
    
    .metric-label {
        font-weight: 500;
        color: inherit;
    }
    
    .metric-val {
        font-weight: 600;
        color: #111827;
        display: flex;
        align-items: center;
    }
    
    .volume-tag {
        font-size: 0.85em;
        color: #6b7280;
        background: #f9fafb;
        padding: 2px 6px;
        border-radius: 4px;
        margin-right: 8px;
        margin-left: 5px;
        border: 1px solid #e5e7eb;
    }
    [data-testid="stAppViewContainer"] .volume-tag {
        background: #333;
        color: #aaa;
        border-color: #444;
    }

    .win-rate {
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 20px;
        color: #fff; 
        font-size: 0.85em;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    </style>
    """,
    unsafe_allow_html=True
)

# -----------------------------------------------------------------------------
# 2. HELPER FUNCTIONS
# -----------------------------------------------------------------------------
def highlight_rows(row):
    style = ''
    outcome = row.get('Outcome', '')
    if outcome == 'WIN':
        style = 'background-color: rgba(0, 204, 150, 0.2)' 
    elif outcome == 'LOSS':
        style = 'background-color: rgba(239, 85, 59, 0.2)'
    return [style] * len(row)

if 'drilldown_filters' not in st.session_state: st.session_state.drilldown_filters = None
for key in ['key_eq', 'key_pie', 'key_day', 'key_week', 'key_best_set', 'key_worst_set', 'key_best_factor', 'key_worst_factor']:
    if key not in st.session_state: st.session_state[key] = 0

@st.dialog("🔍 Drill Down: Trade Details", width="large")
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
                        temp_df = full_df.copy()
                        temp_df['str_col'] = temp_df[real_col].fillna('Unspecified').astype(str)
                        data = temp_df[(temp_df['str_col'] == col_value) & (temp_df['Outcome'] == outcome)]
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
                        temp_df = full_df.copy()
                        temp_df['str_col'] = temp_df[real_col].fillna('Unspecified').astype(str)
                        data = temp_df[temp_df['str_col'] == col_value]
                     else:
                        data = full_df
                else:
                    data = full_df[full_df[col_name] == col_value]
        else:
            data = full_df[full_df[col_name] == col_value]

        st.write(f"Found **{len(data)}** trades.")
        styled_data = data.style.apply(highlight_rows, axis=1)
        column_config = {
            "SCREENSHOT": st.column_config.LinkColumn("Chart Image", help="Click to view", validate="^https://", display_text="View Chart")
        }
        cols_to_show = ["DATE", "PAIR", "Timeframe", "SIDE", "Outcome", "PnL_Points", "KL", "FIB 1", "EMA_Count", "SCREENSHOT", "OBS"]
        cols_to_show = [c for c in cols_to_show if c in data.columns]
        st.dataframe(styled_data, use_container_width=True, column_order=cols_to_show, column_config=column_config)
        
        if st.button("Close & Clear Selection"):
            st.session_state.drilldown_filters = None
            st.rerun()

# -----------------------------------------------------------------------------
# 3. DATA PROCESSING
# -----------------------------------------------------------------------------
@st.cache_data
def load_data(uploaded_file):
    try:
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
        
        df = df.drop(index=0)
        df.rename(columns={'Unnamed: 1': 'Timeframe'}, inplace=True)
        df['DATE'] = pd.to_datetime(df['DATE'], errors='coerce')
        
        # Drop rows with invalid dates to avoid crashes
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
            # Clean Execution Column
            df['EXECUTION'] = df['EXECUTION'].astype(str).str.strip().str.lower()
            # Remove instruction text row if present
            df = df[~df['EXECUTION'].str.contains("do i have executed", na=False)]
            
        return df
    except Exception as e:
        st.error(f"Error loading file: {e}")
        return None

def calculate_results(df):
    df = df.copy()
    for i in range(1, 10):
        if f'DD{i}' in df.columns: df[f'DD{i}'] = pd.to_numeric(df[f'DD{i}'], errors='coerce').fillna(0)
        if f'PM{i}' in df.columns: df[f'PM{i}'] = pd.to_numeric(df[f'PM{i}'], errors='coerce').fillna(0)
    
    df['SL'] = pd.to_numeric(df['SL'], errors='coerce')
    df['TP1'] = pd.to_numeric(df['TP1'], errors='coerce')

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

    return df

# -----------------------------------------------------------------------------
# 4. PAGE: DASHBOARD
# -----------------------------------------------------------------------------
def page_dashboard(df_processed):
    st.sidebar.header("Filters")
    if not df_processed['DATE'].isna().all():
        min_date = df_processed['DATE'].min()
        max_date = df_processed['DATE'].max()
        date_range = st.sidebar.date_input("Select Date Range", [min_date, max_date])
    else:
        date_range = [pd.Timestamp.now(), pd.Timestamp.now()]

    pairs = ['All'] + sorted(df_processed['PAIR'].unique().tolist())
    selected_pair = st.sidebar.selectbox("Select Pair", pairs)
    
    def render_tradingview_chart(pair):
        symbol_map = {'GOLD':'OANDA:XAUUSD','SILVER':'OANDA:XAGUSD','US30':'BLACKBULL:US30','NAS100':'BLACKBULL:US100','DAX':'BLACKBULL:DE30','BTCUSD':'COINBASE:BTCUSD'}
        tv_symbol = symbol_map.get(pair, f"FX:{pair}")
        html_code = f"""<div class="tradingview-widget-container"><div id="tradingview_chart"></div><script type="text/javascript" src="https://s3.tradingview.com/tv.js"></script><script type="text/javascript">new TradingView.widget({{"width": "100%","height": 400,"symbol": "{tv_symbol}","interval": "D","timezone": "Etc/UTC","theme": "light","style": "1","locale": "en","toolbar_bg": "#f1f3f6","enable_publishing": false,"allow_symbol_change": true,"container_id": "tradingview_chart"}});</script></div>"""
        components.html(html_code, height=400)

    if selected_pair != 'All':
        with st.expander(f"📈 Open Live Chart for {selected_pair}", expanded=False):
            render_tradingview_chart(selected_pair)

    tfs = ['All'] + sorted(df_processed['Timeframe'].astype(str).unique().tolist())
    selected_tf = st.sidebar.selectbox("Select Timeframe", tfs)
    exec_options = ['All'] + sorted([x for x in df_processed['EXECUTION'].unique() if x != 'nan'])
    selected_exec = st.sidebar.selectbox("Select Execution Status", exec_options)
    
    mask = (df_processed['DATE'] >= pd.to_datetime(date_range[0])) & (df_processed['DATE'] <= pd.to_datetime(date_range[1]))
    if selected_pair != 'All': mask = mask & (df_processed['PAIR'] == selected_pair)
    if selected_tf != 'All': mask = mask & (df_processed['Timeframe'] == selected_tf)
    if selected_exec != 'All': mask = mask & (df_processed['EXECUTION'] == selected_exec)
    df_filtered = df_processed[mask]
    
    set_cols = {'KL':'KL', 'FIB 1':'Fib', 'TL (2/3/4/BR)':'TL', 'TREND':'Trend', 'BREACH':'Breach', 'EMA_Count':'EMAs'}
    def create_set_signature(row):
        elements = []
        for col_name, display_name in set_cols.items():
            if col_name in row:
                val = row[col_name]
                if pd.notna(val) and str(val).strip() != '' and str(val).lower() != 'nan' and str(val) != '0':
                    if col_name == 'EMA_Count': elements.append(f"{val} EMAs")
                    else: elements.append(f"{display_name}: {val}")
        if not elements: return "No Confluences"
        return " + ".join(elements)
    if not df_filtered.empty: df_filtered['Confluence_Set'] = df_filtered.apply(create_set_signature, axis=1)

    st.sidebar.divider()
    st.sidebar.header("Analysis Settings")
    # UPDATED: Default value 15
    min_trades_threshold = st.sidebar.number_input("Min Trades Threshold", min_value=1, value=15, step=1)

    total_trades = len(df_filtered)
    valid_outcomes = df_filtered[df_filtered['Outcome'].isin(['WIN', 'LOSS'])]
    win_trades = len(valid_outcomes[valid_outcomes['Outcome'] == 'WIN'])
    loss_trades = len(valid_outcomes[valid_outcomes['Outcome'] == 'LOSS'])
    win_rate = (win_trades / len(valid_outcomes) * 100) if len(valid_outcomes) > 0 else 0

    c1, c2, c3, c4 = st.columns(4)
    # UPDATED: Metric labels
    c1.metric("Trades", total_trades)
    c2.metric("Win Rate", f"{win_rate:.1f}%")
    c3.metric("Wins", win_trades)
    c4.metric("Losses", loss_trades)

    if st.session_state.drilldown_filters is not None: show_drilldown(df_filtered)

    st.divider()
    col_left, col_right = st.columns([2, 1])
    with col_left:
        # UPDATED: Centered Title
        st.markdown("<h3 style='text-align: center;'>Equity</h3>", unsafe_allow_html=True)
        
        df_equity = df_filtered[df_filtered['Outcome'].isin(['WIN', 'LOSS', 'Running/BE'])].copy()
        
        if not df_equity.empty:
            df_equity = df_equity.sort_values('DATE')
            
            # Logic for splitting lines if ALL timeframes selected
            if selected_tf == 'All':
                # Helper to categorize
                def cat_tf(tf):
                    s = str(tf).lower()
                    if s in ['d', 'daily', 'd1']: return 'Daily (Swing)'
                    return 'Intraday'
                
                df_equity['Type'] = df_equity['Timeframe'].apply(cat_tf)
                # Calculate cumulative sum per group
                df_equity['Cumulative_PnL'] = df_equity.groupby('Type')['PnL_Points'].cumsum()
                color_arg = 'Type'
            else:
                # Single line
                df_equity['Cumulative_PnL'] = df_equity['PnL_Points'].cumsum()
                color_arg = None

            fig_eq = px.line(df_equity, x='DATE', y='Cumulative_PnL', color=color_arg, markers=False, custom_data=['DATE'])
            
            # UPDATED: Scroll zoom, remove Date label, center title
            fig_eq.update_layout(
                xaxis_title=None,
                title_x=0.5,
                dragmode='pan' # Helps with scrolling feel
            )
            # Enable scroll zoom
            config = {'scrollZoom': True}
            
            event_eq = st.plotly_chart(fig_eq, use_container_width=True, on_select="rerun", selection_mode="points", key=f"eq_{st.session_state.key_eq}", config=config)
            
            if event_eq and event_eq.selection['points']:
                clicked_date = event_eq.selection['points'][0]['customdata'][0]
                st.session_state.drilldown_filters = {'col': 'DATE', 'val': clicked_date, 'outcome': None} 
                st.session_state.key_eq += 1
                st.rerun()

    with col_right:
        st.subheader("Outcome Distribution")
        if not df_filtered.empty:
            fig_pie = px.pie(df_filtered, names='Outcome', hole=0.5, color='Outcome', color_discrete_map={'WIN':'#00CC96', 'LOSS':'#EF553B', 'Running/BE':'#AB63FA', 'N/A':'#E2E2E2'})
            event_pie = st.plotly_chart(fig_pie, use_container_width=True, on_select="rerun", key=f"pie_{st.session_state.key_pie}")
            if event_pie and event_pie.selection['points']:
                clicked_outcome = event_pie.selection['points'][0]['label']
                st.session_state.drilldown_filters = {'col': 'Outcome', 'val': clicked_outcome, 'outcome': clicked_outcome}
                st.session_state.key_pie += 1
                st.rerun()

    st.divider()
    row2_col1, row2_col2 = st.columns(2)
    with row2_col1:
        st.markdown("<h3 style='text-align: center;'>Results by Day of Week</h3>", unsafe_allow_html=True)
        
        day_data = df_filtered[df_filtered['Outcome'].isin(['WIN', 'LOSS'])].copy()
        if not day_data.empty:
            day_counts = day_data.groupby(['DayOfWeek', 'Outcome']).size().reset_index(name='Count')
            week_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            fig_day = px.bar(day_counts, x='DayOfWeek', y='Count', color='Outcome', barmode='group', category_orders={'DayOfWeek': week_order}, color_discrete_map={'WIN':'#00CC96', 'LOSS':'#EF553B'}, custom_data=['DayOfWeek', 'Outcome'])
            
            # UPDATED: No X-Axis Label, No Legend, Big Hover Font, Only Count
            fig_day.update_traces(hovertemplate='<b>%{y}</b><extra></extra>')
            fig_day.update_layout(
                xaxis_title=None, 
                showlegend=False,
                hoverlabel=dict(font_size=20)
            )
            
            event_day = st.plotly_chart(fig_day, use_container_width=True, on_select="rerun", key=f"day_{st.session_state.key_day}")
            if event_day and event_day.selection['points']:
                sel_day = event_day.selection['points'][0]['customdata'][0]
                sel_outcome = event_day.selection['points'][0]['customdata'][1]
                st.session_state.drilldown_filters = {'col': 'DayOfWeek', 'val': sel_day, 'outcome': sel_outcome}
                st.session_state.key_day += 1
                st.rerun()
    with row2_col2:
        st.markdown("<h3 style='text-align: center;'>Results by Week of Month</h3>", unsafe_allow_html=True)
        
        week_data = df_filtered[df_filtered['Outcome'].isin(['WIN', 'LOSS'])].copy()
        if not week_data.empty:
            week_counts = week_data.groupby(['WeekOfMonth', 'Outcome']).size().reset_index(name='Count')
            week_order_list = ['Week 1', 'Week 2', 'Week 3', 'Week 4', 'Week 5']
            fig_week = px.bar(week_counts, x='WeekOfMonth', y='Count', color='Outcome', barmode='group', category_orders={'WeekOfMonth': week_order_list}, color_discrete_map={'WIN':'#00CC96', 'LOSS':'#EF553B'}, custom_data=['WeekOfMonth', 'Outcome'])
            
            # UPDATED: No X-Axis Label, Big Hover Font, Only Count
            fig_week.update_traces(hovertemplate='<b>%{y}</b><extra></extra>')
            fig_week.update_layout(
                xaxis_title=None,
                hoverlabel=dict(font_size=20)
            )
            
            event_week = st.plotly_chart(fig_week, use_container_width=True, on_select="rerun", key=f"week_{st.session_state.key_week}")
            if event_week and event_week.selection['points']:
                sel_week = event_week.selection['points'][0]['customdata'][0]
                sel_outcome = event_week.selection['points'][0]['customdata'][1]
                st.session_state.drilldown_filters = {'col': 'WeekOfMonth', 'val': sel_week, 'outcome': sel_outcome}
                st.session_state.key_week += 1
                st.rerun()

    st.divider()
    calc_df = df_filtered[df_filtered['Outcome'].isin(['WIN', 'LOSS'])].copy()
    if not calc_df.empty:
        set_stats = calc_df.groupby('Confluence_Set').agg(Total=('Outcome', 'count'), Wins=('Outcome', lambda x: (x == 'WIN').sum())).reset_index()
        set_stats['WinRate'] = (set_stats['Wins'] / set_stats['Total']) * 100
        set_stats = set_stats[set_stats['Total'] >= min_trades_threshold]
        set_stats['Label'] = set_stats.apply(lambda x: f"{x['WinRate']:.1f}% (n={x['Total']})", axis=1)
        if not set_stats.empty:
            top_5_best = set_stats.sort_values(by=['WinRate', 'Total'], ascending=[False, False]).head(5)
            top_5_worst = set_stats.sort_values(by=['WinRate', 'Total'], ascending=[True, False]).head(5)
            row3_col1, row3_col2 = st.columns(2)
            with row3_col1:
                st.subheader("🏆 Top 5 Confluence Sets")
                fig_best = px.bar(top_5_best, x='WinRate', y='Confluence_Set', orientation='h', text='Label', color_discrete_sequence=['#00CC96'], title=f"Best Sets (Min {min_trades_threshold} Trades)", custom_data=['Confluence_Set'])
                fig_best.update_layout(yaxis={'categoryorder':'total ascending'})
                event_best = st.plotly_chart(fig_best, use_container_width=True, on_select="rerun", key=f"best_{st.session_state.key_best_set}")
                if event_best and event_best.selection['points']:
                    sel_set = event_best.selection['points'][0]['customdata'][0]
                    st.session_state.drilldown_filters = {'col': 'temp_set', 'val': sel_set, 'outcome': 'WIN'}
                    st.session_state.key_best_set += 1
                    st.rerun()
            with row3_col2:
                st.subheader("⚠️ Top 5 Worst Confluence Sets")
                fig_worst = px.bar(top_5_worst, x='WinRate', y='Confluence_Set', orientation='h', text='Label', color_discrete_sequence=['#EF553B'], title=f"Worst Sets (Min {min_trades_threshold} Trades)", custom_data=['Confluence_Set'])
                fig_worst.update_layout(yaxis={'categoryorder':'total descending'})
                event_worst = st.plotly_chart(fig_worst, use_container_width=True, on_select="rerun", key=f"worst_{st.session_state.key_worst_set}")
                if event_worst and event_worst.selection['points']:
                    sel_set = event_worst.selection['points'][0]['customdata'][0]
                    st.session_state.drilldown_filters = {'col': 'temp_set', 'val': sel_set, 'outcome': 'LOSS'}
                    st.session_state.key_worst_set += 1
                    st.rerun()

    st.divider()
    with st.expander("Click to view raw data", expanded=False):
        styled_df = df_filtered.style.apply(highlight_rows, axis=1)
        st.dataframe(styled_df)

# -----------------------------------------------------------------------------
# 5. PAGE: WEEKLY REPORTS (DETAILED BREAKDOWN)
# -----------------------------------------------------------------------------
def calc_win_rate(sub_df):
    if sub_df.empty: return 0.0
    completed = sub_df[sub_df['Outcome'].isin(['WIN', 'LOSS'])]
    if completed.empty: return 0.0
    wins = len(completed[completed['Outcome'] == 'WIN'])
    return (wins / len(completed)) * 100

def get_detailed_metrics(df_week):
    if df_week.empty:
        return {'total':0}

    total_rows = len(df_week)
    
    # 1. Executed ('execute')
    mask_exec = df_week['EXECUTION'] == 'execute'
    df_exec = df_week[mask_exec]
    cnt_exec = len(df_exec)
    rate_exec = (cnt_exec / total_rows * 100) if total_rows > 0 else 0
    wr_exec = calc_win_rate(df_exec)
    
    # 2. Missed ('miss') - excludes 'raté' specifically
    mask_miss = (df_week['EXECUTION'].str.contains('miss', na=False)) & (df_week['EXECUTION'] != 'raté')
    df_miss = df_week[mask_miss]
    cnt_miss = len(df_miss)
    rate_miss = (cnt_miss / total_rows * 100) if total_rows > 0 else 0
    wr_miss = calc_win_rate(df_miss)
    
    # 3. Cancelled ('cancel')
    mask_cancel = df_week['EXECUTION'] == 'cancel'
    df_cancel = df_week[mask_cancel]
    cnt_cancel = len(df_cancel)
    wr_cancel = calc_win_rate(df_cancel)
    
    # 4. Raté ('raté')
    mask_rate = df_week['EXECUTION'] == 'raté'
    df_rate = df_week[mask_rate]
    cnt_rate = len(df_rate)
    wr_rate = calc_win_rate(df_rate)
    
    return {
        'total': total_rows,
        'exec': {'count': cnt_exec, 'rate': rate_exec, 'wr': wr_exec},
        'miss': {'count': cnt_miss, 'rate': rate_miss, 'wr': wr_miss},
        'cancel': {'count': cnt_cancel, 'wr': wr_cancel},
        'rate': {'count': cnt_rate, 'wr': wr_rate}
    }

def render_metric_card(title, metrics):
    if metrics['total'] == 0:
        st.markdown(f"""<div class="metric-card"><h3>{title}</h3><p>No data</p></div>""", unsafe_allow_html=True)
        return

    # Helper for Win Rate Color
    def get_wr_color(wr):
        if wr >= 50: return '#00CC96' # Green
        if wr > 0: return '#FFA15A'   # Orange
        return '#888888'              # Grey

    # FIX: Remove ALL newlines to prevent Markdown parser from treating indented lines as code blocks
    html = f"""
<div class="metric-card">
    <h3>{title}</h3>
    <p><b>Total Setups:</b> {metrics['total']}</p>
    <div class="metric-row">
        <span class="metric-label">Executed:</span>
        <span class="metric-val">
            {metrics['exec']['count']} 
            <span class="volume-tag">({metrics['exec']['rate']:.1f}%)</span> 
            <span class="win-rate" style="background-color: {get_wr_color(metrics['exec']['wr'])};">WR: {metrics['exec']['wr']:.1f}%</span>
        </span>
    </div>
    <div class="metric-row">
        <span class="metric-label">Missed:</span>
        <span class="metric-val">
            {metrics['miss']['count']} 
            <span class="volume-tag">({metrics['miss']['rate']:.1f}%)</span>
            <span class="win-rate" style="background-color: {get_wr_color(metrics['miss']['wr'])};">WR: {metrics['miss']['wr']:.1f}%</span>
        </span>
    </div>
    <div class="metric-row">
        <span class="metric-label">Cancelled:</span>
        <span class="metric-val">
            {metrics['cancel']['count']} 
            <span class="win-rate" style="background-color: {get_wr_color(metrics['cancel']['wr'])};">WR: {metrics['cancel']['wr']:.1f}%</span>
        </span>
    </div>
    <div class="metric-row">
        <span class="metric-label">Raté:</span>
        <span class="metric-val">
            {metrics['rate']['count']} 
            <span class="win-rate" style="background-color: {get_wr_color(metrics['rate']['wr'])};">WR: {metrics['rate']['wr']:.1f}%</span>
        </span>
    </div>
</div>
"""
    # CRITICAL FIX: Flatten HTML to single line
    st.markdown(html.replace('\n', ''), unsafe_allow_html=True)

def display_week_stats(df, label):
    st.markdown(f"#### 📅 Period: {label}")
    if df.empty:
        st.warning("No data for this period.")
        return
        
    daily_mask = df['Timeframe'].astype(str).str.lower().isin(['d', 'daily', 'd1'])
    df_daily = df[daily_mask]
    df_intraday = df[~daily_mask]
    
    metrics_daily = get_detailed_metrics(df_daily)
    metrics_intraday = get_detailed_metrics(df_intraday)
    
    c1, c2 = st.columns(2)
    with c1:
        render_metric_card("🌞 Daily (Swing)", metrics_daily)
    with c2:
        render_metric_card("⚡ Intraday (Rest)", metrics_intraday)

def page_weekly_reports(df_processed):
    st.header("📝 Weekly Reports")
    
    tab1, tab2 = st.tabs(["Performance Analysis", "Economic Calendar"])
    
    with tab1:
        # Focus Year
        all_years = sorted(df_processed['Year'].dropna().unique().astype(int).tolist())
        years_options = ["All History"] + [str(y) for y in all_years]
        focus_year = st.radio("Focus Year:", years_options, horizontal=True)
        
        # Get Available Weeks
        if focus_year == "All History":
            available_weeks = sorted(df_processed['WeekISO'].unique().tolist())
        else:
            df_year = df_processed[df_processed['Year'] == int(focus_year)]
            available_weeks = sorted(df_year['WeekISO'].unique().tolist())
            
        if not available_weeks:
            st.info("No weekly data available.")
            return

        # SAFE SLIDER INIT (KEY Fix + Default Fix)
        slider_key = f"slider_{focus_year}_{len(available_weeks)}"
        
        start_week, end_week = st.select_slider(
            "Select Week Range:", 
            options=available_weeks,
            value=(available_weeks[-1], available_weeks[-1]), 
            key=slider_key
        )
        
        # Determine Period Length
        all_weeks_global = sorted(df_processed['WeekISO'].unique().tolist())
        start_idx = all_weeks_global.index(start_week)
        end_idx = all_weeks_global.index(end_week)
        period_len = end_idx - start_idx + 1
        
        # Determine Previous Period
        prev_end_idx = start_idx - 1
        prev_start_idx = prev_end_idx - period_len + 1
        
        prev_period_label = None
        if prev_start_idx >= 0:
            prev_period_label = f"{all_weeks_global[prev_start_idx]} to {all_weeks_global[prev_end_idx]}"
        
        current_period_label = f"{start_week} to {end_week}" if start_week != end_week else start_week

        st.divider()
        
        view_option = st.radio("Compare View:", [f"Selected: {current_period_label}", f"Previous: {prev_period_label}" if prev_period_label else "No Previous Period"], horizontal=True)
        
        if "Selected" in view_option:
            df_view = df_processed[(df_processed['WeekISO'] >= start_week) & (df_processed['WeekISO'] <= end_week)]
            label = current_period_label
        else:
            if not prev_period_label:
                st.warning("No previous period available.")
                return
            p_start = all_weeks_global[prev_start_idx]
            p_end = all_weeks_global[prev_end_idx]
            df_view = df_processed[(df_processed['WeekISO'] >= p_start) & (df_processed['WeekISO'] <= p_end)]
            label = prev_period_label
            
        display_week_stats(df_view, label)
        
        with st.expander(f"View Trades for {label}"):
            st.dataframe(df_view.style.apply(highlight_rows, axis=1))

    with tab2:
        st.subheader("Global Economic Events")
        calendar_html = """
        <div class="tradingview-widget-container"><div class="tradingview-widget-container__widget"></div>
        <script type="text/javascript" src="https://s3.tradingview.com/external-embedding/embed-widget-events.js" async>
        { "width": "100%", "height": "600", "colorTheme": "light", "isTransparent": false, "locale": "en", "importanceFilter": "-1,0,1", "currencyFilter": "USD,EUR,GBP,JPY,AUD,CAD" }
        </script></div>"""
        components.html(calendar_html, height=600, scrolling=True)

# -----------------------------------------------------------------------------
# 6. MAIN APP ROUTING
# -----------------------------------------------------------------------------
def main():
    st.title("📊 Evolutive Trading Dashboard")
    st.markdown("Upload your Excel or CSV trade log.")
    uploaded_file = st.file_uploader("Choose a file", type=['csv', 'xlsx'])
    if uploaded_file is not None:
        df_raw = load_data(uploaded_file)
        if df_raw is not None:
            df_processed = calculate_results(df_raw)
            page = st.sidebar.radio("Navigate", ["Dashboard", "Weekly Reports"])
            if page == "Dashboard": page_dashboard(df_processed)
            else: page_weekly_reports(df_processed)
    else:
        st.info("👆 Please upload your Excel or CSV file to begin.")

if __name__ == "__main__":
    main()
