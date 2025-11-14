import streamlit as st
import pandas as pd
import sys
from pathlib import Path

# Add parent directory to path to import etl and viz modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from etl.db import get_engine
from viz.viz_utils import bar_chart, pie_chart, choropleth_states, create_folium_map
from sqlalchemy import text
import json, os
from streamlit_folium import st_folium

st.set_page_config(page_title='PhonePe Transaction Insights', layout='wide')

st.title('📱 PhonePe Transaction Insights (Local)')
st.markdown("---")

@st.cache_data(ttl=300)  # Cache for 5 minutes
def run_query(sql, params=None):
    engine = get_engine()
    with engine.connect() as conn:
        rs = conn.execute(text(sql), params or {})
        cols = rs.keys()
        data = rs.fetchall()
    return pd.DataFrame(data, columns=cols)

with st.sidebar:
    st.header('Navigation & Controls')
    page = st.radio("Select Page", ["📊 Dashboard", "📈 Business Analytics"])
    
    st.markdown("---")
    st.subheader("Dashboard Views")
    view = st.selectbox('View', ['Overview','Top Entities','Map','Time Series'])

# ============================================================================
# PAGE 1: DASHBOARD
# ============================================================================
if page == "📊 Dashboard":
    st.header("📊 Real-time Transaction Dashboard")
    
    if view == 'Overview':
        st.subheader("📈 Payment Category Analysis")
        sql = 'SELECT payment_category, SUM(amount) as total_amount, SUM(count) as total_count FROM aggregated_transaction GROUP BY payment_category ORDER BY total_amount DESC;'
        try:
            df = run_query(sql)
        except Exception as e:
            st.error('No DB or table yet. Run init_local.py to populate sample data.\n'+str(e))
            df = None
        if df is not None and not df.empty:
            # Display key metrics
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Top Category", df.iloc[0]['payment_category'], 
                         f"₹{df.iloc[0]['total_amount']/1e9:.2f}B")
            with col2:
                st.metric("Total Categories", len(df), "Tracked")
            with col3:
                st.metric("Total Transactions", f"{df['total_count'].sum()/1e6:.2f}M", "Across all categories")
            
            st.markdown("---")
            st.plotly_chart(bar_chart(df, x='payment_category', y='total_amount', title='Transaction Amount by Payment Category'), use_container_width=True)
            st.markdown("---")
            st.subheader("📋 Detailed Category Breakdown")
            st.dataframe(df, use_container_width=True)
    
    if view == 'Top Entities':
        st.subheader("🏆 Top Payment Entities")
        try:
            df = run_query('SELECT name, total_amount, rank FROM top_map ORDER BY rank LIMIT 25;')
            
            if df is not None and not df.empty:
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    top_entity = df.iloc[0]
                    st.metric("🥇 Market Leader", top_entity['name'], 
                             f"Rank: {int(top_entity['rank'])}\n₹{top_entity['total_amount']/1e9:.2f}B")
                
                with col2:
                    st.info("📊 Top 25 Payment Entities by Transaction Volume")
                
                st.markdown("---")
                st.plotly_chart(bar_chart(df, x='name', y='total_amount', 
                               title='Top 25 Entities by Transaction Amount'), use_container_width=True)
                st.markdown("---")
                st.subheader("📋 Entity Rankings")
                st.dataframe(df, use_container_width=True)
        except Exception as e:
            st.error('No top_map table found. Run init_local.py to populate sample data.')
    
    if view == 'Map':
        st.subheader("🗺️ India State-wise Transaction Distribution")
        try:
            geojson_path = Path(__file__).parent / 'india_states_proper.geojson'
            if geojson_path.exists():
                with open(geojson_path) as f:
                    geojson_data = json.load(f)
                
                df = run_query('SELECT state, total_amount, COUNT(*) as transaction_count FROM map_map GROUP BY state;')
                if df is not None and not df.empty:
                    # Sort by amount for better visualization
                    df = df.sort_values('total_amount', ascending=False)
                    
                    # Header with description
                    st.markdown("""
                    <style>
                    .map-header { 
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        padding: 20px;
                        border-radius: 10px;
                        color: white;
                        margin-bottom: 20px;
                    }
                    </style>
                    <div class="map-header">
                        <h3 style="margin: 0; color: white;">💳 Real-time Payment Flow Across India</h3>
                        <p style="margin: 5px 0 0 0; font-size: 14px;">Hover over states to see transaction details. Darker colors indicate higher transaction volumes.</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Top metrics row
                    metric_cols = st.columns(4)
                    
                    with metric_cols[0]:
                        total_amount = df['total_amount'].sum()
                        st.metric("💰 Total Amount", f"₹{total_amount/1e9:.2f}B")
                    
                    with metric_cols[1]:
                        total_txn = df['transaction_count'].sum()
                        st.metric("📊 Total Transactions", f"{total_txn/1e6:.2f}M")
                    
                    with metric_cols[2]:
                        top_state = df.iloc[0]
                        st.metric("🥇 Top State", top_state['state'], f"₹{top_state['total_amount']/1e9:.2f}B")
                    
                    with metric_cols[3]:
                        avg_per_state = total_amount / len(df)
                        st.metric("📈 Avg per State", f"₹{avg_per_state/1e9:.2f}B")
                    
                    st.markdown("---")
                    
                    # Display Folium map
                    st.write("### 🌏 Interactive Map - Click on states for details")
                    folium_map = create_folium_map(df, geojson_data, 'state', 'total_amount')
                    st_folium(folium_map, width=1200, height=700)
                    
                    st.markdown("---")
                    
                    # Top and Bottom states comparison
                    col_top, col_bottom = st.columns(2)
                    
                    with col_top:
                        st.write("### 🏆 Top 10 States by Transaction Amount")
                        top_10 = df.nlargest(10, 'total_amount')[['state', 'total_amount', 'transaction_count']].copy()
                        top_10['total_amount'] = top_10['total_amount'].apply(lambda x: f"₹{x/1e9:.2f}B")
                        top_10 = top_10.rename(columns={'state': 'State', 'total_amount': 'Amount', 'transaction_count': 'Transactions'})
                        st.dataframe(top_10, use_container_width=True, hide_index=True)
                    
                    with col_bottom:
                        st.write("### 📉 Bottom 10 States by Transaction Amount")
                        bottom_10 = df.nsmallest(10, 'total_amount')[['state', 'total_amount', 'transaction_count']].copy()
                        bottom_10['total_amount'] = bottom_10['total_amount'].apply(lambda x: f"₹{x/1e9:.2f}B")
                        bottom_10 = bottom_10.rename(columns={'state': 'State', 'total_amount': 'Amount', 'transaction_count': 'Transactions'})
                        st.dataframe(bottom_10, use_container_width=True, hide_index=True)
                    
                    st.markdown("---")
                    
                    # Full state breakdown with visualization
                    st.write("### 📋 Complete State-wise Breakdown")
                    
                    # Create a bar chart of all states
                    import plotly.graph_objects as go
                    fig_bar = go.Figure()
                    fig_bar.add_trace(go.Bar(
                        y=df['state'],
                        x=df['total_amount'],
                        orientation='h',
                        marker=dict(
                            color=df['total_amount'],
                            colorscale='Viridis',
                            showscale=True,
                            colorbar=dict(title="Amount (₹)")
                        ),
                        text=df['total_amount'].apply(lambda x: f"₹{x/1e9:.2f}B"),
                        textposition='outside',
                        hovertemplate='<b>%{y}</b><br>Amount: ₹%{x/1e9:.2f}B<extra></extra>'
                    ))
                    fig_bar.update_layout(
                        title='Transaction Amount by State',
                        xaxis_title='Amount (₹)',
                        yaxis_title='State',
                        height=600,
                        margin=dict(l=150, r=100)
                    )
                    st.plotly_chart(fig_bar, use_container_width=True)
                    
                    st.markdown("---")
                    
                    # Detailed data table
                    st.write("### 📊 Detailed State Data")
                    df_display = df.copy()
                    df_display['total_amount'] = df_display['total_amount'].apply(lambda x: f"₹{x/1e9:.2f}B")
                    df_display['transaction_count'] = df_display['transaction_count'].astype(int)
                    df_display = df_display.rename(columns={
                        'state': 'State',
                        'total_amount': 'Total Amount',
                        'transaction_count': 'Transaction Count'
                    })
                    st.dataframe(df_display, use_container_width=True, hide_index=True)
                    
                else:
                    st.error('No map data found. Run init_local.py to populate sample data.')
            else:
                st.error('GeoJSON file not found at streamlit_app/india_states.geojson')
        except Exception as e:
            st.error(f'Error loading map: {str(e)}')
    
    if view == 'Time Series':
        st.subheader("📊 Transaction Trends Over Time") 
        try:
            ts = run_query("SELECT year||'_'||quarter as period, SUM(amount) as total_amount, SUM(count) as transaction_count FROM aggregated_transaction GROUP BY year, quarter ORDER BY year, quarter;")
            
            if ts is not None and not ts.empty:
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    st.metric("Latest Period", ts.iloc[-1]['period'] if not ts.empty else 'N/A',
                             f"₹{ts.iloc[-1]['total_amount']/1e9:.2f}B" if not ts.empty else 'N/A')
                
                with col2:
                    st.info("📈 Year-Quarter Transaction Trends")
                
                st.markdown("---")
                st.plotly_chart(bar_chart(ts, x='period', y='total_amount',
                               title='Transaction Amount Trend by Quarter'), use_container_width=True)
                
                st.markdown("---")
                st.subheader("📋 Quarterly Performance Data")
                st.dataframe(ts, use_container_width=True)
            else:
                st.error('No time series data available.')
        except Exception as e:
            st.error(f'No data yet. Run init_local.py to populate sample data. Error: {str(e)}')

# ============================================================================
# PAGE 2: BUSINESS ANALYTICS
# ============================================================================
elif page == "📈 Business Analytics":
    st.header("📈 PhonePe Business Analytics - 5 Strategic Case Studies")
    st.markdown("---")
    
    # Import the case studies
    sys.path.insert(0, str(Path(__file__).parent))
    from pages import business_analytics as ba
    
    case_studies = {
        "🎯 Case Study 1: Transaction Dynamics": ba.case_study_1_transaction_dynamics,
        "💳 Case Study 2: Payment Categories": ba.case_study_2_payment_categories,
        "🏆 Case Study 3: Top Entities": ba.case_study_3_top_entities,
        "🌍 Case Study 4: Geographic Expansion": ba.case_study_4_geographic_expansion,
    }
    
    with st.sidebar:
        st.subheader("Business Analysis")
        selected_study = st.radio("Select Case Study", list(case_studies.keys()), key="business_cases")
    
    case_studies[selected_study]() 
