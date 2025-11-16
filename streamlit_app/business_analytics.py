"""
PhonePe Business Case Studies - Analytics Module
5 Selected Case Studies for Strategic Insights
"""
import streamlit as st
import pandas as pd
from sqlalchemy import text
import sys
from pathlib import Path
import json
import folium
from streamlit_folium import st_folium

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from etl.db import get_engine
from viz.viz_utils import bar_chart, pie_chart

@st.cache_data(ttl=300)  # Cache for 5 minutes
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
    Identify high-potential states for market expansion with interactive map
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
        
        # Create tabs for different views
        tab1, tab2, tab3 = st.tabs(["📊 Analytics", "🗺️ Interactive Map", "📋 Data Table"])
        
        with tab1:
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
            
            st.info("""
            **Expansion Strategy:**
            - Tier 1: High volume + High avg transaction = Core markets
            - Tier 2: High volume + Low avg transaction = Volume growth opportunities
            - Tier 3: Low volume + High avg transaction = Premium segment expansion
            """)
        
        with tab2:
            st.markdown("### 🌏 Interactive Map - Click on States for Details")
            
            # Import necessary libraries for map
            import json
            import folium
            from streamlit_folium import st_folium
            
            geojson_path = Path(__file__).parent / 'india_states_proper.geojson'
            
            if geojson_path.exists():
                with open(geojson_path) as f:
                    geojson_data = json.load(f)
                
                # Create map
                india_map = folium.Map(
                    location=[20.5937, 78.9629],
                    zoom_start=5,
                    tiles='OpenStreetMap'
                )
                
                # Normalize data for color scaling
                min_amount = df_expansion['total_amount'].min()
                max_amount = df_expansion['total_amount'].max()
                
                # Create state-to-amount mapping
                state_data = dict(zip(df_expansion['state'], df_expansion[['total_amount', 'avg_transaction', 'transaction_records']]))
                
                # Add choropleth layer
                folium.Choropleth(
                    geo_data=geojson_data,
                    name='Transaction Amount by State',
                    data=df_expansion,
                    columns=['state', 'total_amount'],
                    key_on='properties.name',
                    fill_color='YlGnBu',
                    fill_opacity=0.7,
                    line_opacity=0.5,
                    legend_name='Total Transaction Amount (₹)',
                    nan_fill_color='lightgray'
                ).add_to(india_map)
                
                # Add state popups with details
                for feature in geojson_data['features']:
                    state_name = feature['properties'].get('name', '')
                    if state_name in state_data:
                        data = state_data[state_name]
                        popup_text = f"""
                        <b>{state_name}</b><br>
                        Total Amount: ₹{data['total_amount']/1e9:.2f}B<br>
                        Avg Transaction: ₹{data['avg_transaction']/1e9:.2f}B<br>
                        Transaction Records: {int(data['transaction_records'])}
                        """
                        folium.Popup(popup_text, max_width=250).add_to(
                            folium.GeoJson(
                                feature,
                                style_function=lambda x, amt=data['total_amount']: {
                                    'fillColor': 'green' if amt > max_amount * 0.5 else 'orange' if amt > max_amount * 0.25 else 'red',
                                    'color': 'black',
                                    'weight': 1,
                                    'opacity': 0.7
                                }
                            ).add_to(india_map)
                        )
                
                # Display map
                st_folium(india_map, width=1200, height=600)
                
                st.success("✅ Click on any state to see transaction details!")
            else:
                st.warning("⚠️ GeoJSON file not found. Please ensure `india_states_proper.geojson` is in the streamlit_app folder.")
        
        with tab3:
            st.markdown("### 📋 State-wise Expansion Data")
            st.dataframe(df_expansion, use_container_width=True)
        
    except Exception as e:
        st.error(f"Error in Case Study 4: {str(e)}")


    # ...existing code...
        
    except Exception as e:
        st.error(f"Error in Case Study 5: {str(e)}")


def show_business_analytics():
    """Main function to display all business case studies"""
    st.set_page_config(page_title='PhonePe Business Analytics', layout='wide')
    st.title("📊 PhonePe Business Analytics Dashboard")
    st.markdown("---")
    
    # Select case study
    case_studies = {
        "🎯 Case Study 1: Transaction Dynamics": case_study_1_transaction_dynamics,
        "💳 Case Study 2: Payment Categories": case_study_2_payment_categories,
        "🏆 Case Study 3: Top Entities": case_study_3_top_entities,
        "🌍 Case Study 4: Geographic Expansion": case_study_4_geographic_expansion,
    }
    
    with st.sidebar:
        st.header("📚 Business Case Studies")
        selected_study = st.radio("Select Analysis", list(case_studies.keys()))
        
        st.markdown("---")
        st.markdown("""
        ### About These Case Studies
        These analyses cover key PhonePe business scenarios:
        - Transaction dynamics and growth patterns
        - Payment method preferences
        - Competitive market positioning
        - Geographic expansion opportunities
        - Segment performance analysis
        """)
    
    # Run selected case study
    case_studies[selected_study]()


if __name__ == "__main__":
    show_business_analytics()
