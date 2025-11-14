import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import folium
from folium import plugins
import json


def bar_chart(df, x, y, title=None):
    return px.bar(df, x=x, y=y, title=title)


def pie_chart(df, names, values, title=None):
    return px.pie(df, names=names, values=values, title=title)


def create_folium_map(df, geojson, locations_col, values_col):
    """Create a proper interactive choropleth map of India states using Folium.
    
    Args:
        df: DataFrame with state data
        geojson: GeoJSON feature collection
        locations_col: Column name for state names
        values_col: Column name for values to display
    
    Returns:
        Folium map object
    """
    # Create base map centered on India
    m = folium.Map(
        location=[20.5937, 78.9629],
        zoom_start=5,
        tiles='OpenStreetMap'
    )
    
    # Prepare data for choropleth
    state_values = dict(zip(df[locations_col], df[values_col]))
    
    # Create choropleth layer
    folium.Choropleth(
        geo_data=geojson,
        name='Transaction Amount',
        data=df,
        columns=[locations_col, values_col],
        key_on='feature.properties.name',
        fill_color='YlOrRd',
        fill_opacity=0.8,
        line_opacity=0.9,
        line_color='black',
        line_weight=2,
        legend_name='Amount (₹)',
        nan_fill_color='#d0d0d0',
        show=True
    ).add_to(m)
    
    # Add GeoJsonTooltip for better hover info
    folium.GeoJson(
        geojson,
        style_function=lambda x: {
            'fillOpacity': 0,
            'weight': 0
        },
        tooltip=folium.GeoJsonTooltip(
            fields=['name'],
            aliases=['State: '],
            sticky=False
        )
    ).add_to(m)
    
    # Add popups with detailed info on click
    for feature in geojson['features']:
        state_name = feature['properties']['name']
        if state_name in state_values:
            amount = state_values[state_name]
            
            folium.GeoJson(
                feature,
                style_function=lambda x, amt=amount: {
                    'fillOpacity': 0,
                    'weight': 0
                },
                popup=folium.Popup(
                    f'<b style="font-size:14px">{state_name}</b><br>' +
                    f'Amount: <b>₹{amount:,.0f}</b><br>' +
                    f'₹{amount/1e9:.2f}B',
                    max_width=250
                )
            ).add_to(m)
    
    # Add layer control
    folium.LayerControl().add_to(m)
    
    return m


def choropleth_states(df, geojson, featureidkey, locations_col, values_col, title=None):
    """Create a professional choropleth map of India states matching reference design.
    
    Displays transaction amounts by state with red/orange gradient for better visibility.
    """
    fig = px.choropleth(
        df,
        geojson=geojson,
        locations=locations_col,
        color=values_col,
        featureidkey=featureidkey,
        title=title,
        color_continuous_scale="YlOrRd",  # Yellow-Orange-Red scale like the reference
        hover_name=locations_col,
        hover_data={
            values_col: ':.2f',
            locations_col: False
        },
        labels={values_col: "Amount (₹)"},
        color_continuous_midpoint=df[values_col].median() if not df.empty else 0
    )

    # Update layout to match professional map design
    fig.update_geos(
        scope='asia',
        projection_type='mercator',
        showland=True,
        landcolor='rgb(243, 243, 243)',
        coastlinecolor='rgb(100, 100, 100)',
        coastlinewidth=1.5,
        showcoastlines=True,
        countrycolor='rgb(50, 50, 50)',
        countrywidth=1.5,
        showcountries=True,
        showlakes=False,
        oceancolor='rgb(255, 255, 255)',
        showocean=True,
        center=dict(lon=78.5, lat=21.0),
        fitbounds='geojson',
        visible=True
    )
    
    fig.update_traces(
        hovertemplate='<b>%{customdata[0]}</b><br>' +
                      'Amount: ₹%{z:,.0f}<br>' +
                      '<extra></extra>',
        customdata=df[[locations_col]].values,
        marker_line_color='rgb(100, 100, 100)',
        marker_line_width=1
    )
    
    fig.update_layout(
        coloraxis_colorbar=dict(
            title="Amount (₹)",
            thickness=15,
            len=0.6,
            x=1.05,
            tickformat=',.0f'
        ),
        height=700,
        margin=dict(l=0, r=80, t=50, b=0),
        font=dict(family="Arial, sans-serif", size=11),
        paper_bgcolor='rgb(255, 255, 255)',
        plot_bgcolor='rgb(255, 255, 255)',
        showlegend=False
    )

    return fig
