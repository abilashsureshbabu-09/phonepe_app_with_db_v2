"""
PhonePe Business Case Studies - Analytics Module
5 Selected Case Studies for Strategic Insights
"""
import streamlit as st
import pandas as pd
from sqlalchemy import text
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from etl.db import get_engine
from viz.viz_utils import bar_chart, pie_chart, choropleth_states
import json

def run_query(sql, params=None):
    """Execute SQL query and return DataFrame"""
    engine = get_engine()
    with engine.connect() as conn:
        rs = conn.execute(text(sql), params or {})
        cols = rs.keys()
        data = rs.fetchall()
    return pd.DataFrame(data, columns=cols)


# ============================================================================
# CASE STUDY 1: Transaction Dynamics Across States and Quarters
# ============================================================================
def case_study_1_transaction_dynamics():
    """
    Decoding Transaction Dynamics on PhonePe
    Analyze transaction patterns across states and quarters to identify growth trends
    """
    st.subheader("📊 Case Study 1: Transaction Dynamics Across States & Quarters")
    
    try:
        # Top states by transaction amount
        sql = """
        SELECT state, SUM(total_amount) as total_amount, COUNT(*) as transaction_count
        FROM map_map
        GROUP BY state
        ORDER BY total_amount DESC
        LIMIT 10
        """
        df_states = run_query(sql)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Top State", df_states.iloc[0]['state'] if not df_states.empty else 'N/A',
                     f"₹{df_states.iloc[0]['total_amount']/1e9:.2f}B" if not df_states.empty else 'N/A')
            st.plotly_chart(bar_chart(df_states, x='state', y='total_amount', 
                           title='Top 10 States by Transaction Amount'), use_container_width=True)
        
        with col2:
            # Quarter-wise trend
            sql_quarter = """
            SELECT year || '_' || quarter as period, SUM(total_amount) as amount
            FROM map_map
            GROUP BY year, quarter
            ORDER BY year, quarter
            """
            df_quarter = run_query(sql_quarter)
            st.plotly_chart(bar_chart(df_quarter, x='period', y='amount',
                           title='Transaction Trend by Quarter'), use_container_width=True)
        
        st.dataframe(df_states, use_container_width=True)
        
        # Key Insights
        st.info("""
        **Key Insights:**
        - Identify states with highest transaction volumes for targeted expansion
        - Monitor quarter-over-quarter trends to spot growth patterns
        - States showing consistent growth are priority markets for investment
        """)
        
    except Exception as e:
        st.error(f"Error in Case Study 1: {str(e)}")


# ============================================================================
# CASE STUDY 2: Payment Category Performance Analysis
# ============================================================================
def case_study_2_payment_categories():
    """
    Payment Category Dominance Analysis
    Understand which payment methods dominate across different segments
    """
    st.subheader("💳 Case Study 2: Payment Category Performance & Trends")
    
    try:
        # Payment categories analysis
        sql = """
        SELECT payment_category, 
               SUM(amount) as total_amount, 
               SUM(count) as total_count,
               ROUND(AVG(amount), 2) as avg_transaction
        FROM aggregated_transaction
        GROUP BY payment_category
        ORDER BY total_amount DESC
        """
        df_categories = run_query(sql)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Top Category", 
                     df_categories.iloc[0]['payment_category'] if not df_categories.empty else 'N/A',
                     f"₹{df_categories.iloc[0]['total_amount']/1e9:.2f}B" if not df_categories.empty else 'N/A')
            st.plotly_chart(pie_chart(df_categories, names='payment_category', values='total_amount',
                           title='Market Share by Payment Category'), use_container_width=True)
        
        with col2:
            st.metric("Highest Transaction Count Category",
                     df_categories.loc[df_categories['total_count'].idxmax(), 'payment_category'] if not df_categories.empty else 'N/A',
                     f"{df_categories['total_count'].max()/1e6:.2f}M" if not df_categories.empty else 'N/A')
            st.plotly_chart(bar_chart(df_categories, x='payment_category', y='total_count',
                           title='Transaction Count by Category'), use_container_width=True)
        
        st.dataframe(df_categories, use_container_width=True)
        
        st.success("""
        **Strategic Recommendations:**
        - Focus on strengthening dominant payment categories
        - Identify under-performing categories for improvement initiatives
        - Optimize UX for high-volume categories to reduce friction
        """)
        
    except Exception as e:
        st.error(f"Error in Case Study 2: {str(e)}")


# ============================================================================
# CASE STUDY 3: Top Performing Entities Analysis
# ============================================================================
def case_study_3_top_entities():
    """
    Top Performing Entities and Market Leaders
    Analyze which payment apps/entities lead the market
    """
    st.subheader("🏆 Case Study 3: Market Leadership - Top Performing Entities")
    
    try:
        sql = """
        SELECT name, total_amount, rank, year, quarter
        FROM top_map
        ORDER BY rank ASC
        LIMIT 15
        """
        df_top = run_query(sql)
        
        if not df_top.empty:
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.plotly_chart(bar_chart(df_top, x='name', y='total_amount',
                               title='Top 15 Payment Entities by Transaction Volume'), use_container_width=True)
            
            with col2:
                top_entity = df_top.iloc[0]
                st.metric("Market Leader", top_entity['name'],
                         f"Rank: {int(top_entity['rank'])}\n₹{top_entity['total_amount']/1e9:.2f}B")
                
                market_share = (df_top.iloc[0]['total_amount'] / df_top['total_amount'].sum()) * 100
                st.metric("Leader's Market Share", f"{market_share:.1f}%")
            
            st.dataframe(df_top, use_container_width=True)
            
            st.warning("""
            **Competitive Intelligence:**
            - Top entities set industry benchmarks
            - Analyze feature offerings of leaders for competitive parity
            - Monitor market share shifts quarter-over-quarter
            - Identify differentiation opportunities
            """)
        else:
            st.info("No top entity data available")
            
    except Exception as e:
        st.error(f"Error in Case Study 3: {str(e)}")


# ============================================================================
# CASE STUDY 4: Geographic Expansion Opportunity Analysis
# ============================================================================
def case_study_4_geographic_expansion():
    """
    Geographic Expansion Opportunities
    Identify high-potential states for market expansion
    """
    st.subheader("🌍 Case Study 4: Geographic Expansion Opportunity Analysis")
    
    try:
        # States by growth potential and volume
        sql = """
        SELECT 
            state,
            COUNT(*) as transaction_records,
            SUM(total_amount) as total_amount,
            ROUND(AVG(total_amount), 2) as avg_transaction,
            ROUND(MAX(total_amount), 2) as peak_transaction
        FROM map_map
        GROUP BY state
        ORDER BY total_amount DESC
        """
        df_expansion = run_query(sql)
        
        # Load GeoJSON for map
        geojson_path = Path(__file__).parent.parent / 'india_states.geojson'
        if geojson_path.exists():
            with open(geojson_path) as f:
                geojson_data = json.load(f)
            
            # Create India map visualization
            st.subheader("📍 Transaction Distribution Across India")
            map_chart = choropleth_states(df_expansion, geojson_data, 'properties.name', 'state', 'total_amount', 
                                         title='State-wise Transaction Amount Distribution')
            st.plotly_chart(map_chart, use_container_width=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("States with Highest Opportunity", 
                     len(df_expansion),
                     "High-growth potential markets")
            st.plotly_chart(bar_chart(df_expansion.head(10), x='state', y='total_amount',
                           title='Top 10 States for Expansion'), use_container_width=True)
        
        with col2:
            # States by average transaction (efficiency)
            df_efficiency = df_expansion.nlargest(10, 'avg_transaction')
            st.metric("Most Efficient Market",
                     df_efficiency.iloc[0]['state'] if not df_efficiency.empty else 'N/A',
                     f"Avg: ₹{df_efficiency.iloc[0]['avg_transaction']/1e9:.2f}B" if not df_efficiency.empty else 'N/A')
            st.plotly_chart(bar_chart(df_efficiency, x='state', y='avg_transaction',
                           title='Top 10 States by Average Transaction Value'), use_container_width=True)
        
        st.dataframe(df_expansion, use_container_width=True)
        
        st.info("""
        **Expansion Strategy:**
        - Tier 1: High volume + High avg transaction = Core markets
        - Tier 2: High volume + Low avg transaction = Volume growth opportunities
        - Tier 3: Low volume + High avg transaction = Premium segment expansion
        """)
        
    except Exception as e:
        st.error(f"Error in Case Study 4: {str(e)}")


# ============================================================================
# CASE STUDY 5: Segment Performance Analysis
# ============================================================================
def case_study_5_segment_performance():
    """
    Segment Performance and Category Mix Analysis
    Understand the composition and performance of different segments
    """
    st.subheader("📈 Case Study 5: Segment Performance & Category Mix Analysis")
    
    try:
        # Instrument type performance
        sql = """
        SELECT 
            instrument_type,
            payment_category,
            SUM(amount) as total_amount,
            SUM(count) as transaction_count,
            ROUND(AVG(amount), 2) as avg_amount
        FROM aggregated_transaction
        WHERE instrument_type IS NOT NULL
        GROUP BY instrument_type, payment_category
        ORDER BY total_amount DESC
        LIMIT 20
        """
        df_segments = run_query(sql)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Top instruments
            sql_instruments = """
            SELECT instrument_type, SUM(amount) as total_amount
            FROM aggregated_transaction
            WHERE instrument_type IS NOT NULL
            GROUP BY instrument_type
            ORDER BY total_amount DESC
            """
            df_instr = run_query(sql_instruments)
            st.plotly_chart(pie_chart(df_instr, names='instrument_type', values='total_amount',
                           title='Market Share by Payment Instrument'), use_container_width=True)
        
        with col2:
            st.plotly_chart(bar_chart(df_segments.head(10), x='instrument_type', y='total_amount',
                           title='Top Payment Instrument-Category Combinations'), use_container_width=True)
        
        # Detailed segment table
        st.dataframe(df_segments, use_container_width=True)
        
        st.success("""
        **Segment Insights:**
        - Identify dominant instrument types for each category
        - Optimize user experience for top instrument-category pairs
        - Cross-sell opportunities between underperforming instruments
        - Focus development on high-growth segments
        """)
        
    except Exception as e:
        st.error(f"Error in Case Study 5: {str(e)}")


# Main page setup
st.set_page_config(page_title='PhonePe Business Analytics', layout='wide')
st.title("📊 PhonePe Business Analytics Dashboard")
st.markdown("### 5 Strategic Case Studies for Market Insights")
st.markdown("---")

# Select case study
case_studies = {
    "🎯 Case Study 1: Transaction Dynamics": case_study_1_transaction_dynamics,
    "💳 Case Study 2: Payment Categories": case_study_2_payment_categories,
    "🏆 Case Study 3: Top Entities": case_study_3_top_entities,
    "🌍 Case Study 4: Geographic Expansion": case_study_4_geographic_expansion,
    "📈 Case Study 5: Segment Performance": case_study_5_segment_performance,
}

with st.sidebar:
    st.header("📚 Business Case Studies")
    selected_study = st.radio("Select Analysis", list(case_studies.keys()))
    
    st.markdown("---")
    st.markdown("""
    ### About These Case Studies
    These analyses cover key PhonePe business scenarios:
    - **Case 1:** Transaction dynamics and growth patterns
    - **Case 2:** Payment method preferences
    - **Case 3:** Competitive market positioning
    - **Case 4:** Geographic expansion opportunities
    - **Case 5:** Segment performance analysis
    """)

# Run selected case study
case_studies[selected_study]()
