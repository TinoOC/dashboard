import streamlit as st
import pandas as pd
import plotly.express as px

# -----------------------------------------------------------------------------
# 1. PAGE CONFIGURATION & CUSTOM FONTS
# -----------------------------------------------------------------------------
st.set_page_config(page_title="Trading Journal Dashboard", layout="wide")

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@400;700&family=Space+Grotesk:wght@700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Roboto', sans-serif;
    }
    
    h1, h2, h3 {
        font-family: 'Space Grotesk', sans-serif !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# -----------------------------------------------------------------------------
# 2. STYLE HELPER FUNCTION
# -----------------------------------------------------------------------------
def highlight_rows(row):
    style = ''
    outcome = row.get('Outcome', '')
    
    if outcome == 'WIN':
        style = 'background-color: rgba(0, 204, 150, 0.2)' 
    elif outcome == 'LOSS':
        style = 'background-color: rgba(239, 85, 59, 0.2)'
        
    return [style] * len(row)

# -----------------------------------------------------------------------------
# 3. SESSION STATE MANAGEMENT
# -----------------------------------------------------------------------------
if 'drilldown_data' not in st.session_state:
    st.session_state.drilldown_data = None

# Keys to force chart resets
if 'key_eq' not in st.session_state: st.session_state.key_eq = 0
if 'key_pie' not in st.session_state: st.session_state.key_pie = 0
if 'key_day' not in st.session_state: st.session_state.key_day = 0
if 'key_week' not in st.session_state: st.session_state.key_week = 0
if 'key_best_set' not in st.session_state: st.session_state.key_best_set = 0
if 'key_worst_set' not in st.session_state: st.session_state.key_worst_set = 0
if 'key_best_factor' not in st.session_state: st.session_state.key_best_factor = 0
if 'key_worst_factor' not in st.session_state: st.session_state.key_worst_factor = 0

# -----------------------------------------------------------------------------
# 4. HELPER: DRILL DOWN MODAL
# -----------------------------------------------------------------------------
@st.dialog("🔍 Drill Down: Trade Details", width="large")
def show_drilldown():
    if st.session_state.drilldown_data is not None:
        data = st.session_state.drilldown_data
        st.write(f"Showing **{len(data)}** trades.")
        
        styled_data = data.style.apply(highlight_rows, axis=1)
        
        # We try to show relevant columns + the confluence columns
        cols_to_show = ["DATE", "PAIR", "Timeframe", "SIDE", "Outcome", "PnL_Points", "KL", "FIB 1", "EMA_Count", "OBS"]
        # Filter to only existing columns
        cols_to_show = [c for c in cols_to_show if c in data.columns]
        
        st.dataframe(styled_data, use_container_width=True, column_order=cols_to_show)
        
        if st.button("Close & Clear Selection"):
            st.session_state.drilldown_data = None
            st.rerun()

# -----------------------------------------------------------------------------
# 5. DATA LOADING FUNCTION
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
        
        df['DayOfWeek'] = df['DATE'].dt.day_name()
        
        def get_week_of_month(date):
            if pd.isna(date): return 0
            return (date.day - 1) // 7 + 1

        df['WeekOfMonth'] = df['DATE'].apply(get_week_of_month)
        df['WeekLabel'] = "Week " + df['WeekOfMonth'].astype(str)

        if 'EXECUTION' in df.columns:
            df['EXECUTION'] = df['EXECUTION'].astype(str).str.strip()
            
        return df
        
    except Exception as e:
        st.error(f"Error loading file: {e}")
        return None

# -----------------------------------------------------------------------------
# 6. LOGIC ENGINE
# -----------------------------------------------------------------------------
def calculate_results(df):
    df = df.copy()
    
    for i in range(1, 10):
        if f'DD{i}' in df.columns:
            df[f'DD{i}'] = pd.to_numeric(df[f'DD{i}'], errors='coerce').fillna(0)
        if f'PM{i}' in df.columns:
            df[f'PM{i}'] = pd.to_numeric(df[f'PM{i}'], errors='coerce').fillna(0)
    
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
    
    # --- CLEAN CONFLUENCE COLUMNS ---
    if 'TREND' in df.columns:
        df['TREND'] = df['TREND'].astype(str).str.lower().str.strip()
    if 'BREACH' in df.columns:
        df['BREACH'] = df['BREACH'].fillna('No').apply(lambda x: 'Yes' if str(x).lower() == 'x' else ('No' if x == 'No' else str(x)))

    # --- CALCULATE EMA COUNT (0, 1, or 2) ---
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
# 7. MAIN DASHBOARD VISUALS
# -----------------------------------------------------------------------------
def main():
    st.title("📊 Evolutive Trading Dashboard")
    st.markdown("Upload your Excel or CSV trade log. **Click on charts to see details.**")

    uploaded_file = st.file_uploader("Choose a file", type=['csv', 'xlsx'])

    if uploaded_file is not None:
        
        df_raw = load_data(uploaded_file)
        
        if df_raw is not None:
            df_processed = calculate_results(df_raw)

            # --- FILTERS ---
            st.sidebar.header("Filters")
            
            if not df_processed['DATE'].isna().all():
                min_date = df_processed['DATE'].min()
                max_date = df_processed['DATE'].max()
                date_range = st.sidebar.date_input("Select Date Range", [min_date, max_date])
            else:
                date_range = [pd.Timestamp.now(), pd.Timestamp.now()]

            pairs = ['All'] + sorted(df_processed['PAIR'].unique().tolist())
            selected_pair = st.sidebar.selectbox("Select Pair", pairs)
            
            tfs = ['All'] + sorted(df_processed['Timeframe'].astype(str).unique().tolist())
            selected_tf = st.sidebar.selectbox("Select Timeframe", tfs)
            
            exec_options = ['All'] + sorted([x for x in df_processed['EXECUTION'].unique() if x != 'nan'])
            selected_exec = st.sidebar.selectbox("Select Execution Status", exec_options)

            # SETTINGS
            st.sidebar.divider()
            st.sidebar.header("Analysis Settings")
            min_trades_threshold = st.sidebar.number_input(
                "Min Trades Threshold", 
                min_value=1, 
                value=3, 
                step=1,
                help="Minimum number of trades required for a factor/set to appear in the top lists."
            )

            mask = (df_processed['DATE'] >= pd.to_datetime(date_range[0])) & (df_processed['DATE'] <= pd.to_datetime(date_range[1]))
            if selected_pair != 'All': mask = mask & (df_processed['PAIR'] == selected_pair)
            if selected_tf != 'All': mask = mask & (df_processed['Timeframe'] == selected_tf)
            if selected_exec != 'All': mask = mask & (df_processed['EXECUTION'] == selected_exec)
                
            df_filtered = df_processed[mask]

            # --- METRICS ---
            total_trades = len(df_filtered)
            valid_outcomes = df_filtered[df_filtered['Outcome'].isin(['WIN', 'LOSS'])]
            win_trades = len(valid_outcomes[valid_outcomes['Outcome'] == 'WIN'])
            loss_trades = len(valid_outcomes[valid_outcomes['Outcome'] == 'LOSS'])
            win_rate = (win_trades / len(valid_outcomes) * 100) if len(valid_outcomes) > 0 else 0

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Total Rows", total_trades)
            c2.metric("Win Rate (Valid)", f"{win_rate:.1f}%")
            c3.metric("Wins", win_trades)
            c4.metric("Losses", loss_trades)

            # --- CHECK DRILLDOWN STATE ---
            if st.session_state.drilldown_data is not None:
                show_drilldown()

            # --- ROW 1: EQUITY & PIE CHART ---
            st.divider()
            col_left, col_right = st.columns([2, 1])
            
            with col_left:
                st.subheader("Equity Curve (+1/-1)")
                df_equity = df_filtered[df_filtered['Outcome'].isin(['WIN', 'LOSS', 'Running/BE'])].copy()
                
                if not df_equity.empty:
                    df_equity = df_equity.sort_values('DATE')
                    df_equity['Cumulative_PnL'] = df_equity['PnL_Points'].cumsum()
                    
                    fig_eq = px.line(df_equity, x='DATE', y='Cumulative_PnL', markers=True, custom_data=['DATE'])
                    
                    event_eq = st.plotly_chart(
                        fig_eq, use_container_width=True, on_select="rerun", selection_mode="points",
                        key=f"eq_{st.session_state.key_eq}"
                    )
                    
                    if event_eq and event_eq.selection['points']:
                        clicked_date = event_eq.selection['points'][0]['customdata'][0]
                        st.session_state.drilldown_data = df_filtered[df_filtered['DATE'] == clicked_date]
                        st.session_state.key_eq += 1
                        st.rerun()

            with col_right:
                st.subheader("Outcome Distribution")
                if not df_filtered.empty:
                    fig_pie = px.pie(df_filtered, names='Outcome', hole=0.5, color='Outcome',
                                     color_discrete_map={'WIN':'#00CC96', 'LOSS':'#EF553B', 'Running/BE':'#AB63FA', 'N/A':'#E2E2E2'})
                    
                    event_pie = st.plotly_chart(
                        fig_pie, use_container_width=True, on_select="rerun", 
                        key=f"pie_{st.session_state.key_pie}"
                    )
                    
                    if event_pie and event_pie.selection['points']:
                        clicked_outcome = event_pie.selection['points'][0]['label']
                        st.session_state.drilldown_data = df_filtered[df_filtered['Outcome'] == clicked_outcome]
                        st.session_state.key_pie += 1
                        st.rerun()

            # --- ROW 2: BAR CHARTS (TIME) ---
            st.divider()
            row2_col1, row2_col2 = st.columns(2)
            
            with row2_col1:
                st.subheader("Results by Day of Week")
                day_data = df_filtered[df_filtered['Outcome'].isin(['WIN', 'LOSS'])].copy()
                if not day_data.empty:
                    day_counts = day_data.groupby(['DayOfWeek', 'Outcome']).size().reset_index(name='Count')
                    week_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
                    
                    fig_day = px.bar(
                        day_counts, x='DayOfWeek', y='Count', color='Outcome', barmode='group',
                        category_orders={'DayOfWeek': week_order},
                        color_discrete_map={'WIN':'#00CC96', 'LOSS':'#EF553B'},
                        custom_data=['DayOfWeek', 'Outcome']
                    )
                    
                    event_day = st.plotly_chart(
                        fig_day, use_container_width=True, on_select="rerun", 
                        key=f"day_{st.session_state.key_day}"
                    )
                    
                    if event_day and event_day.selection['points']:
                        sel_day = event_day.selection['points'][0]['customdata'][0]
                        sel_outcome = event_day.selection['points'][0]['customdata'][1]
                        st.session_state.drilldown_data = df_filtered[
                            (df_filtered['DayOfWeek'] == sel_day) & (df_filtered['Outcome'] == sel_outcome)
                        ]
                        st.session_state.key_day += 1
                        st.rerun()
            
            with row2_col2:
                st.subheader("Results by Week of Month")
                week_data = df_filtered[df_filtered['Outcome'].isin(['WIN', 'LOSS'])].copy()
                if not week_data.empty:
                    week_counts = week_data.groupby(['WeekLabel', 'Outcome']).size().reset_index(name='Count')
                    week_order_list = ['Week 1', 'Week 2', 'Week 3', 'Week 4', 'Week 5']
                    
                    fig_week = px.bar(
                        week_counts, x='WeekLabel', y='Count', color='Outcome', barmode='group',
                        category_orders={'WeekLabel': week_order_list},
                        color_discrete_map={'WIN':'#00CC96', 'LOSS':'#EF553B'},
                        custom_data=['WeekLabel', 'Outcome']
                    )
                    
                    event_week = st.plotly_chart(
                        fig_week, use_container_width=True, on_select="rerun",
                        key=f"week_{st.session_state.key_week}"
                    )
                    
                    if event_week and event_week.selection['points']:
                        sel_week = event_week.selection['points'][0]['customdata'][0]
                        sel_outcome = event_week.selection['points'][0]['customdata'][1]
                        st.session_state.drilldown_data = df_filtered[
                            (df_filtered['WeekLabel'] == sel_week) & (df_filtered['Outcome'] == sel_outcome)
                        ]
                        st.session_state.key_week += 1
                        st.rerun()

            # --- ROW 3: CONFLUENCE SETS (COMBINATIONS) ---
            st.divider()
            
            set_cols = {
                'KL': 'KL',
                'FIB 1': 'Fib',
                'TL (2/3/4/BR)': 'TL',
                'TREND': 'Trend',
                'BREACH': 'Breach',
                'EMA_Count': 'EMAs' 
            }
            
            def create_set_signature(row):
                elements = []
                for col_name, display_name in set_cols.items():
                    if col_name in row:
                        val = row[col_name]
                        if pd.notna(val) and str(val).strip() != '' and str(val).lower() != 'nan' and str(val) != '0':
                            if col_name == 'EMA_Count':
                                elements.append(f"{val} EMAs")
                            else:
                                elements.append(f"{display_name}: {val}")
                
                if not elements: return "No Confluences"
                return " + ".join(elements)

            calc_df = df_filtered[df_filtered['Outcome'].isin(['WIN', 'LOSS'])].copy()
            
            if not calc_df.empty:
                calc_df['Confluence_Set'] = calc_df.apply(create_set_signature, axis=1)
                
                set_stats = calc_df.groupby('Confluence_Set').agg(
                    Total=('Outcome', 'count'),
                    Wins=('Outcome', lambda x: (x == 'WIN').sum())
                ).reset_index()
                
                set_stats['WinRate'] = (set_stats['Wins'] / set_stats['Total']) * 100
                set_stats = set_stats[set_stats['Total'] >= min_trades_threshold]
                
                # Create Display Label with Count
                set_stats['Label'] = set_stats.apply(lambda x: f"{x['WinRate']:.1f}% (n={x['Total']})", axis=1)

                if not set_stats.empty:
                    top_5_best = set_stats.sort_values(by=['WinRate', 'Total'], ascending=[False, False]).head(5)
                    top_5_worst = set_stats.sort_values(by=['WinRate', 'Total'], ascending=[True, False]).head(5)
                    
                    row3_col1, row3_col2 = st.columns(2)
                    
                    with row3_col1:
                        st.subheader("🏆 Top 5 Confluence Sets")
                        fig_best = px.bar(
                            top_5_best, x='WinRate', y='Confluence_Set', orientation='h',
                            text='Label', # <--- SHOWS "65% (n=10)"
                            color_discrete_sequence=['#00CC96'],
                            title=f"Best Sets (Min {min_trades_threshold} Trades)", custom_data=['Confluence_Set']
                        )
                        fig_best.update_layout(yaxis={'categoryorder':'total ascending'})
                        
                        event_best = st.plotly_chart(fig_best, use_container_width=True, on_select="rerun", key=f"best_{st.session_state.key_best_set}")
                        
                        if event_best and event_best.selection['points']:
                            sel_set = event_best.selection['points'][0]['customdata'][0]
                            temp_df = df_filtered.copy()
                            temp_df['temp_set'] = temp_df.apply(create_set_signature, axis=1)
                            st.session_state.drilldown_data = temp_df[temp_df['temp_set'] == sel_set].drop(columns=['temp_set'])
                            st.session_state.key_best_set += 1
                            st.rerun()

                    with row3_col2:
                        st.subheader("⚠️ Top 5 Worst Confluence Sets")
                        fig_worst = px.bar(
                            top_5_worst, x='WinRate', y='Confluence_Set', orientation='h',
                            text='Label', # <--- SHOWS "20% (n=8)"
                            color_discrete_sequence=['#EF553B'],
                            title=f"Worst Sets (Min {min_trades_threshold} Trades)", custom_data=['Confluence_Set']
                        )
                        fig_worst.update_layout(yaxis={'categoryorder':'total descending'})
                        
                        event_worst = st.plotly_chart(fig_worst, use_container_width=True, on_select="rerun", key=f"worst_{st.session_state.key_worst_set}")
                        
                        if event_worst and event_worst.selection['points']:
                            sel_set = event_worst.selection['points'][0]['customdata'][0]
                            temp_df = df_filtered.copy()
                            temp_df['temp_set'] = temp_df.apply(create_set_signature, axis=1)
                            st.session_state.drilldown_data = temp_df[temp_df['temp_set'] == sel_set].drop(columns=['temp_set'])
                            st.session_state.key_worst_set += 1
                            st.rerun()

            # --- ROW 4: TOP INDIVIDUAL FACTORS (Top 10) ---
            st.divider()
            
            factor_cols = {
                'PAIR': 'Pair', 'Timeframe': 'TF', 'SIDE': 'Side', 'KL': 'KL', 
                'FIB 1': 'Fib', 'EMA_Count': 'EMAs', 'TL (2/3/4/BR)': 'TL', 
                'TREND': 'Trend', 'BREACH': 'Breach', 'DayOfWeek': 'Day'
            }
            
            factor_stats_list = []
            
            if not calc_df.empty:
                for col, label in factor_cols.items():
                    if col in calc_df.columns:
                        groups = calc_df.groupby(calc_df[col].fillna('Unspecified').astype(str))
                        for val, group in groups:
                            if val == 'Unspecified': continue
                            total = len(group)
                            if total < min_trades_threshold: continue
                            
                            wins = len(group[group['Outcome'] == 'WIN'])
                            wr = (wins / total) * 100
                            
                            factor_stats_list.append({
                                'Factor': f"{label}: {val}",
                                'Original_Col': col,
                                'Original_Val': val,
                                'WinRate': wr,
                                'Total': total
                            })
            
                factor_df = pd.DataFrame(factor_stats_list)

                if not factor_df.empty:
                    # Create Label with Count
                    factor_df['Label'] = factor_df.apply(lambda x: f"{x['WinRate']:.1f}% (n={x['Total']})", axis=1)
                    
                    # Sort Top 10 Best/Worst
                    top_10_best = factor_df.sort_values(by=['WinRate', 'Total'], ascending=[False, False]).head(10)
                    top_10_worst = factor_df.sort_values(by=['WinRate', 'Total'], ascending=[True, False]).head(10)
                    
                    row4_col1, row4_col2 = st.columns(2)
                    
                    with row4_col1:
                        st.subheader("⭐ Top 10 Best Factors")
                        fig_fbest = px.bar(
                            top_10_best, x='WinRate', y='Factor', orientation='h',
                            text='Label', # <--- SHOWS "70% (n=15)"
                            color_discrete_sequence=['#00CC96'],
                            title=f"Highest Win Rate (Min {min_trades_threshold} Trades)", custom_data=['Original_Col', 'Original_Val']
                        )
                        fig_fbest.update_layout(yaxis={'categoryorder':'total ascending'})
                        
                        event_fbest = st.plotly_chart(fig_fbest, use_container_width=True, on_select="rerun", key=f"fbest_{st.session_state.key_best_factor}")
                        
                        if event_fbest and event_fbest.selection['points']:
                            col_name = event_fbest.selection['points'][0]['customdata'][0]
                            col_val = event_fbest.selection['points'][0]['customdata'][1]
                            temp_df = df_filtered.copy()
                            temp_df['temp_filter'] = temp_df[col_name].fillna('Unspecified').astype(str)
                            st.session_state.drilldown_data = temp_df[temp_df['temp_filter'] == col_val].drop(columns=['temp_filter'])
                            st.session_state.key_best_factor += 1
                            st.rerun()

                    with row4_col2:
                        st.subheader("🛑 Top 10 Worst Factors")
                        fig_fworst = px.bar(
                            top_10_worst, x='WinRate', y='Factor', orientation='h',
                            text='Label', # <--- SHOWS "30% (n=5)"
                            color_discrete_sequence=['#EF553B'],
                            title=f"Lowest Win Rate (Min {min_trades_threshold} Trades)", custom_data=['Original_Col', 'Original_Val']
                        )
                        fig_fworst.update_layout(yaxis={'categoryorder':'total descending'})
                        
                        event_fworst = st.plotly_chart(fig_fworst, use_container_width=True, on_select="rerun", key=f"fworst_{st.session_state.key_worst_factor}")
                        
                        if event_fworst and event_fworst.selection['points']:
                            col_name = event_fworst.selection['points'][0]['customdata'][0]
                            col_val = event_fworst.selection['points'][0]['customdata'][1]
                            temp_df = df_filtered.copy()
                            temp_df['temp_filter'] = temp_df[col_name].fillna('Unspecified').astype(str)
                            st.session_state.drilldown_data = temp_df[temp_df['temp_filter'] == col_val].drop(columns=['temp_filter'])
                            st.session_state.key_worst_factor += 1
                            st.rerun()

            # --- DATA PREVIEW ---
            st.divider()
            with st.expander("Click to view raw data", expanded=False):
                styled_df = df_filtered.style.apply(highlight_rows, axis=1)
                st.dataframe(styled_df)
                
    else:
        st.info("👆 Please upload your Excel or CSV file to begin analysis.")

if __name__ == "__main__":
    main()