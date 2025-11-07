"""
Interactive Dashboard for Review Analysis Results
Visualizes sentiment and theme analysis with charts and statistics
"""

import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Page configuration
st.set_page_config(
    page_title="Review Analysis Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# LinkedIn-style CSS
st.markdown("""
<style>
    /* LinkedIn Color Scheme */
    :root {
        --linkedin-blue: #0077b5;
        --linkedin-blue-dark: #005885;
        --linkedin-blue-light: #e6f3f8;
        --linkedin-gray: #f3f2ef;
        --linkedin-gray-dark: #666666;
        --linkedin-text: #000000;
        --linkedin-text-light: #666666;
        --linkedin-border: #e0e0e0;
        --linkedin-white: #ffffff;
    }
    
    /* Main Container */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }
    
    /* Header Style - LinkedIn-like */
    .main-header {
        font-size: 2rem;
        font-weight: 600;
        color: var(--linkedin-blue);
        text-align: left;
        padding: 1.5rem 0 0.5rem 0;
        border-bottom: 2px solid var(--linkedin-blue);
        margin-bottom: 2rem;
    }
    
    /* Subheader Style */
    h2, h3 {
        color: var(--linkedin-text) !important;
        font-weight: 600 !important;
        margin-top: 2rem !important;
        margin-bottom: 1rem !important;
    }
    
    /* Metric Cards - LinkedIn Card Style */
    .stMetric {
        background-color: var(--linkedin-white) !important;
        padding: 1.5rem !important;
        border-radius: 8px !important;
        border: 1px solid var(--linkedin-border) !important;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05) !important;
        transition: box-shadow 0.2s ease !important;
    }
    
    .stMetric:hover {
        box-shadow: 0 4px 8px rgba(0,0,0,0.1) !important;
    }
    
    .stMetric label {
        color: var(--linkedin-text-light) !important;
        font-size: 0.875rem !important;
        font-weight: 500 !important;
    }
    
    .stMetric [data-testid="stMetricValue"] {
        color: var(--linkedin-text) !important;
        font-size: 1.75rem !important;
        font-weight: 600 !important;
    }
    
    .stMetric [data-testid="stMetricDelta"] {
        font-size: 0.875rem !important;
    }
    
    /* Sidebar - LinkedIn Style */
    .css-1d391kg {
        background-color: var(--linkedin-gray) !important;
    }
    
    [data-testid="stSidebar"] {
        background-color: var(--linkedin-white) !important;
        border-right: 1px solid var(--linkedin-border) !important;
    }
    
    [data-testid="stSidebar"] .stSelectbox label,
    [data-testid="stSidebar"] h3 {
        color: var(--linkedin-text) !important;
        font-weight: 600 !important;
    }
    
    /* Cards/Containers */
    .card-container {
        background-color: var(--linkedin-white);
        border: 1px solid var(--linkedin-border);
        border-radius: 8px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05);
    }
    
    /* Buttons and Selectboxes */
    .stSelectbox > div > div {
        background-color: var(--linkedin-white) !important;
        border: 1px solid var(--linkedin-border) !important;
        border-radius: 4px !important;
    }
    
    /* Divider */
    hr {
        border: none;
        border-top: 1px solid var(--linkedin-border);
        margin: 2rem 0;
    }
    
    /* Text Colors */
    p, span {
        color: var(--linkedin-text) !important;
    }
    
    /* Info/Alert Boxes */
    .stAlert {
        border-left: 4px solid var(--linkedin-blue) !important;
        background-color: var(--linkedin-blue-light) !important;
    }
    
    /* Expander Style */
    .streamlit-expanderHeader {
        background-color: var(--linkedin-white) !important;
        border: 1px solid var(--linkedin-border) !important;
        border-radius: 4px !important;
        padding: 0.75rem 1rem !important;
    }
    
    /* Chart Containers */
    .js-plotly-plot {
        background-color: var(--linkedin-white) !important;
        border-radius: 8px !important;
    }
    
    /* Table Style */
    .dataframe {
        border: 1px solid var(--linkedin-border) !important;
        border-radius: 8px !important;
        overflow: hidden;
    }
    
    /* Footer */
    footer {
        visibility: hidden;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# Load data
@st.cache_data
def load_data():
    """Load and cache the analyzed reviews data"""
    try:
        df = pd.read_csv("data/comments_analyzed.csv")
        return df
    except FileNotFoundError:
        st.error("❌ File not found: data/comments_analyzed.csv")
        st.stop()
        return None
    except Exception as e:
        st.error(f"❌ Error loading data: {e}")
        st.stop()
        return None

# Load data
df = load_data()

# Check if data loaded successfully
if df is None or df.empty:
    st.error("❌ No data available. Please ensure data/comments_analyzed.csv exists.")
    st.stop()

# LinkedIn-style Header
st.markdown("""
<div class="main-header">
    <div style="display: flex; align-items: center; gap: 1rem;">
        <svg width="32" height="32" viewBox="0 0 24 24" fill="#0077b5">
            <path d="M20.5 2h-17A1.5 1.5 0 002 3.5v17A1.5 1.5 0 003.5 22h17a1.5 1.5 0 001.5-1.5v-17A1.5 1.5 0 0020.5 2zM8 19H5v-9h3zM6.5 8.25A1.75 1.75 0 118.3 6.5a1.75 1.75 0 01-1.8 1.75zM19 19h-3v-4.74c0-1.5-.03-3.45-2.1-3.45-2.1 0-2.42 1.64-2.42 3.33V19h-3v-9h2.83v1.3h.04c.4-.75 1.37-1.54 2.82-1.54 3 0 3.57 2 3.57 4.6V19z"/>
        </svg>
        <span>Review Analysis Dashboard</span>
    </div>
</div>
""", unsafe_allow_html=True)

# Sidebar filters - LinkedIn style
st.sidebar.markdown("""
<div style="padding: 1rem 0; border-bottom: 1px solid #e0e0e0; margin-bottom: 1.5rem;">
    <h3 style="color: #000000; font-weight: 600; margin: 0;">Filters</h3>
</div>
""", unsafe_allow_html=True)

# Language filter
languages = ['All'] + sorted(df['lang'].unique().tolist())
selected_language = st.sidebar.selectbox("Language", languages)

# Sentiment filter
sentiments = ['All'] + sorted(df['sentiment'].unique().tolist())
selected_sentiment = st.sidebar.selectbox("Sentiment", sentiments)

# Theme filter
themes = ['All'] + sorted(df['theme'].unique().tolist())
selected_theme = st.sidebar.selectbox("Theme", themes)

# Apply filters
df_filtered = df.copy()
if selected_language != 'All':
    df_filtered = df_filtered[df_filtered['lang'] == selected_language]
if selected_sentiment != 'All':
    df_filtered = df_filtered[df_filtered['sentiment'] == selected_sentiment]
if selected_theme != 'All':
    df_filtered = df_filtered[df_filtered['theme'] == selected_theme]

# Key Metrics - LinkedIn Card Style
st.markdown("""
<div style="margin: 2rem 0 1.5rem 0;">
    <h2 style="color: #000000; font-weight: 600; margin-bottom: 1rem;">Key Metrics</h2>
    <p style="color: #666666; font-size: 0.875rem; margin-bottom: 1.5rem;">Overview of review analysis statistics</p>
</div>
""", unsafe_allow_html=True)
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Reviews", f"{len(df_filtered):,}", 
              delta=f"{len(df_filtered) - len(df):,}" if len(df_filtered) != len(df) else None)

with col2:
    positive_pct = (df_filtered['sentiment'] == 'positive').sum() / len(df_filtered) * 100
    st.metric("Positive Reviews", f"{positive_pct:.1f}%",
              delta=f"{(df_filtered['sentiment'] == 'positive').sum():,} reviews")

with col3:
    negative_pct = (df_filtered['sentiment'] == 'negative').sum() / len(df_filtered) * 100
    st.metric("Negative Reviews", f"{negative_pct:.1f}%",
              delta=f"{(df_filtered['sentiment'] == 'negative').sum():,} reviews")

with col4:
    neutral_pct = (df_filtered['sentiment'] == 'neutral').sum() / len(df_filtered) * 100
    st.metric("Neutral Reviews", f"{neutral_pct:.1f}%",
              delta=f"{(df_filtered['sentiment'] == 'neutral').sum():,} reviews")

st.markdown("---")

# Main visualizations
col_left, col_right = st.columns(2)

# Sentiment Distribution - Pie Chart
with col_left:
    st.markdown("""
    <div style="background: white; border: 1px solid #e0e0e0; border-radius: 8px; padding: 1.5rem; margin-bottom: 1rem;">
        <h3 style="color: #000000; font-weight: 600; margin-bottom: 0.5rem;">Sentiment Distribution</h3>
        <p style="color: #666666; font-size: 0.875rem; margin: 0;">Analysis of review sentiments</p>
    </div>
    """, unsafe_allow_html=True)
    sentiment_counts = df_filtered['sentiment'].value_counts()
    
    # LinkedIn-style color mapping
    sentiment_colors = {
        'positive': '#0077b5',  # LinkedIn blue for positive
        'negative': '#d93025',  # Professional red for negative
        'neutral': '#666666'    # LinkedIn gray for neutral
    }
    colors = [sentiment_colors.get(s, '#3498db') for s in sentiment_counts.index]
    
    fig_sentiment = px.pie(
        values=sentiment_counts.values,
        names=sentiment_counts.index,
        color=sentiment_counts.index,
        color_discrete_map=sentiment_colors,
        hole=0.4
    )
    fig_sentiment.update_traces(
        textposition='inside',
        textinfo='percent+label',
        hovertemplate='<b>%{label}</b><br>Count: %{value}<br>Percentage: %{percent}<extra></extra>'
    )
    fig_sentiment.update_layout(
        showlegend=True,
        height=400,
        margin=dict(l=20, r=20, t=20, b=20)
    )
    st.plotly_chart(fig_sentiment, width='stretch')
    
    # Sentiment statistics
    st.markdown("**Breakdown:**")
    for sentiment, count in sentiment_counts.items():
        pct = (count / len(df_filtered)) * 100
        st.markdown(f"- **{sentiment.capitalize()}**: {count:,} reviews ({pct:.1f}%)")

# Theme Distribution - Pie Chart
with col_right:
    st.markdown("""
    <div style="background: white; border: 1px solid #e0e0e0; border-radius: 8px; padding: 1.5rem; margin-bottom: 1rem;">
        <h3 style="color: #000000; font-weight: 600; margin-bottom: 0.5rem;">Theme Distribution</h3>
        <p style="color: #666666; font-size: 0.875rem; margin: 0;">Analysis of review themes</p>
    </div>
    """, unsafe_allow_html=True)
    theme_counts = df_filtered['theme'].value_counts()
    
    # LinkedIn-style color mapping for themes
    theme_colors = {
        'Product': '#0077b5',   # LinkedIn blue
        'Price': '#00a0dc',     # Light LinkedIn blue
        'Delivery': '#005885',  # Dark LinkedIn blue
        'Service': '#0073b1',   # Medium LinkedIn blue
        'Overall': '#666666'    # LinkedIn gray
    }
    colors_theme = [theme_colors.get(t, '#95a5a6') for t in theme_counts.index]
    
    fig_theme = px.pie(
        values=theme_counts.values,
        names=theme_counts.index,
        color=theme_counts.index,
        color_discrete_map=theme_colors,
        hole=0.4
    )
    fig_theme.update_traces(
        textposition='inside',
        textinfo='percent+label',
        hovertemplate='<b>%{label}</b><br>Count: %{value}<br>Percentage: %{percent}<extra></extra>'
    )
    fig_theme.update_layout(
        showlegend=True,
        height=400,
        margin=dict(l=20, r=20, t=20, b=20)
    )
    st.plotly_chart(fig_theme, width='stretch')
    
    # Theme statistics
    st.markdown("**Breakdown:**")
    for theme, count in theme_counts.items():
        pct = (count / len(df_filtered)) * 100
        st.markdown(f"- **{theme}**: {count:,} reviews ({pct:.1f}%)")

st.markdown("---")

# Sentiment by Language - Bar Chart
st.markdown("""
<div style="background: white; border: 1px solid #e0e0e0; border-radius: 8px; padding: 1.5rem; margin: 2rem 0 1rem 0;">
    <h3 style="color: #000000; font-weight: 600; margin-bottom: 0.5rem;">Sentiment Analysis by Language</h3>
    <p style="color: #666666; font-size: 0.875rem; margin: 0;">Comparing sentiments across different languages</p>
</div>
""", unsafe_allow_html=True)
sentiment_by_lang = pd.crosstab(df_filtered['lang'], df_filtered['sentiment'])

fig_lang_sentiment = px.bar(
    sentiment_by_lang,
    x=sentiment_by_lang.index,
    y=sentiment_by_lang.columns,
    barmode='group',
    color_discrete_map=sentiment_colors,
    labels={'value': 'Number of Reviews', 'lang': 'Language', 'variable': 'Sentiment'},
    title="Sentiment Distribution by Language"
)
fig_lang_sentiment.update_layout(
    height=400,
    xaxis_title="Language",
    yaxis_title="Number of Reviews",
    legend_title="Sentiment"
)
st.plotly_chart(fig_lang_sentiment, width='stretch')

# Theme by Language - Bar Chart
st.markdown("""
<div style="background: white; border: 1px solid #e0e0e0; border-radius: 8px; padding: 1.5rem; margin: 2rem 0 1rem 0;">
    <h3 style="color: #000000; font-weight: 600; margin-bottom: 0.5rem;">Theme Analysis by Language</h3>
    <p style="color: #666666; font-size: 0.875rem; margin: 0;">Comparing themes across different languages</p>
</div>
""", unsafe_allow_html=True)
theme_by_lang = pd.crosstab(df_filtered['lang'], df_filtered['theme'])

fig_lang_theme = px.bar(
    theme_by_lang,
    x=theme_by_lang.index,
    y=theme_by_lang.columns,
    barmode='group',
    color_discrete_map=theme_colors,
    labels={'value': 'Number of Reviews', 'lang': 'Language', 'variable': 'Theme'},
    title="Theme Distribution by Language"
)
fig_lang_theme.update_layout(
    height=400,
    xaxis_title="Language",
    yaxis_title="Number of Reviews",
    legend_title="Theme"
)
st.plotly_chart(fig_lang_theme, width='stretch')

st.markdown("---")

# Cross-tabulation: Sentiment vs Theme
st.markdown("""
<div style="background: white; border: 1px solid #e0e0e0; border-radius: 8px; padding: 1.5rem; margin: 2rem 0 1rem 0;">
    <h3 style="color: #000000; font-weight: 600; margin-bottom: 0.5rem;">Sentiment vs Theme Cross-Analysis</h3>
    <p style="color: #666666; font-size: 0.875rem; margin: 0;">Understanding how sentiment varies across different themes</p>
</div>
""", unsafe_allow_html=True)
sentiment_theme = pd.crosstab(df_filtered['sentiment'], df_filtered['theme'])

fig_cross = px.bar(
    sentiment_theme,
    x=sentiment_theme.index,
    y=sentiment_theme.columns,
    barmode='group',
    color_discrete_map=theme_colors,
    labels={'value': 'Number of Reviews', 'sentiment': 'Sentiment', 'variable': 'Theme'},
    title="How Sentiment Varies Across Different Themes"
)
fig_cross.update_layout(
    height=400,
    xaxis_title="Sentiment",
    yaxis_title="Number of Reviews",
    legend_title="Theme"
)
st.plotly_chart(fig_cross, width='stretch')

# Heatmap
st.markdown("""
<div style="background: white; border: 1px solid #e0e0e0; border-radius: 8px; padding: 1.5rem; margin: 2rem 0 1rem 0;">
    <h3 style="color: #000000; font-weight: 600; margin-bottom: 0.5rem;">Sentiment-Theme Heatmap</h3>
    <p style="color: #666666; font-size: 0.875rem; margin: 0;">Visual correlation matrix between sentiments and themes</p>
</div>
""", unsafe_allow_html=True)
fig_heatmap = px.imshow(
    sentiment_theme,
    labels=dict(x="Theme", y="Sentiment", color="Count"),
    x=sentiment_theme.columns,
    y=sentiment_theme.index,
    color_continuous_scale="Blues",  # LinkedIn blue scale
    aspect="auto"
)
fig_heatmap.update_layout(height=300)
st.plotly_chart(fig_heatmap, width='stretch')

st.markdown("---")

# Detailed Statistics Table
st.markdown("""
<div style="background: white; border: 1px solid #e0e0e0; border-radius: 8px; padding: 1.5rem; margin: 2rem 0 1rem 0;">
    <h3 style="color: #000000; font-weight: 600; margin-bottom: 0.5rem;">Detailed Statistics</h3>
    <p style="color: #666666; font-size: 0.875rem; margin: 0;">Comprehensive breakdown of the analysis data</p>
</div>
""", unsafe_allow_html=True)

col_stat1, col_stat2 = st.columns(2)

with col_stat1:
    st.markdown("**Sentiment by Language:**")
    st.dataframe(
        sentiment_by_lang.style.background_gradient(cmap='Blues', axis=0),
        width='stretch'
    )

with col_stat2:
    st.markdown("**Theme by Language:**")
    st.dataframe(
        theme_by_lang.style.background_gradient(cmap='Greens', axis=0),
        width='stretch'
    )

# Sample Reviews
st.markdown("""
<div style="background: white; border: 1px solid #e0e0e0; border-radius: 8px; padding: 1.5rem; margin: 2rem 0 1rem 0;">
    <h3 style="color: #000000; font-weight: 600; margin-bottom: 0.5rem;">Sample Reviews</h3>
    <p style="color: #666666; font-size: 0.875rem; margin: 0;">Browse through sample reviews with interactive filters</p>
</div>
""", unsafe_allow_html=True)

# Filter options for sample reviews
sample_sentiment = st.selectbox("Filter by Sentiment (for samples)", 
                                ['All'] + sorted(df_filtered['sentiment'].unique().tolist()),
                                key='sample_sentiment')
sample_theme = st.selectbox("Filter by Theme (for samples)",
                            ['All'] + sorted(df_filtered['theme'].unique().tolist()),
                            key='sample_theme')

df_samples = df_filtered.copy()
if sample_sentiment != 'All':
    df_samples = df_samples[df_samples['sentiment'] == sample_sentiment]
if sample_theme != 'All':
    df_samples = df_samples[df_samples['theme'] == sample_theme]

num_samples = st.slider("Number of samples to show", 1, 20, 5)

if len(df_samples) > 0:
    samples = df_samples.sample(n=min(num_samples, len(df_samples)))
    
    for idx, row in samples.iterrows():
        sentiment_emoji = {
            'positive': '😊',
            'negative': '😞',
            'neutral': '😐'
        }
        emoji = sentiment_emoji.get(row['sentiment'], '📝')
        
        with st.expander(f"{emoji} {row['sentiment'].upper()} - {row['theme']} ({row['lang'].upper()})"):
            st.write(f"**Review:** {row['text']}")
            st.write(f"**Language:** {row['lang']} | **Sentiment:** {row['sentiment']} | **Theme:** {row['theme']}")
else:
    st.info("No reviews match the selected filters.")

# Insights Section
st.markdown("""
<div style="background: #e6f3f8; border-left: 4px solid #0077b5; border-radius: 4px; padding: 1.5rem; margin: 2rem 0 1rem 0;">
    <h3 style="color: #000000; font-weight: 600; margin-bottom: 0.5rem;">Key Insights</h3>
    <p style="color: #666666; font-size: 0.875rem; margin: 0;">Automated analysis and recommendations</p>
</div>
""", unsafe_allow_html=True)

insights = []

# Sentiment insights
most_common_sentiment = df_filtered['sentiment'].value_counts().index[0]
most_common_sentiment_pct = (df_filtered['sentiment'] == most_common_sentiment).sum() / len(df_filtered) * 100
insights.append(f"📊 **Most common sentiment**: {most_common_sentiment.capitalize()} ({most_common_sentiment_pct:.1f}% of reviews)")

# Theme insights
most_common_theme = df_filtered['theme'].value_counts().index[0]
most_common_theme_pct = (df_filtered['theme'] == most_common_theme).sum() / len(df_filtered) * 100
insights.append(f"🎯 **Most discussed theme**: {most_common_theme} ({most_common_theme_pct:.1f}% of reviews)")

# Language insights
if 'lang' in df_filtered.columns:
    lang_counts = df_filtered['lang'].value_counts()
    if len(lang_counts) > 1:
        most_common_lang = lang_counts.index[0]
        insights.append(f"🌍 **Most reviews in**: {most_common_lang.upper()} ({lang_counts[most_common_lang]:,} reviews)")

# Sentiment-Theme correlation
if len(df_filtered) > 0:
    # Find which theme has most positive reviews
    positive_by_theme = df_filtered[df_filtered['sentiment'] == 'positive']['theme'].value_counts()
    if len(positive_by_theme) > 0:
        most_positive_theme = positive_by_theme.index[0]
        insights.append(f"✅ **Most positive theme**: {most_positive_theme} ({positive_by_theme[most_positive_theme]} positive reviews)")
    
    # Find which theme has most negative reviews
    negative_by_theme = df_filtered[df_filtered['sentiment'] == 'negative']['theme'].value_counts()
    if len(negative_by_theme) > 0:
        most_negative_theme = negative_by_theme.index[0]
        insights.append(f"❌ **Most negative theme**: {most_negative_theme} ({negative_by_theme[most_negative_theme]} negative reviews)")

for insight in insights:
    st.markdown(f"- {insight}")

# Footer - LinkedIn Style
st.markdown("""
<div style='border-top: 1px solid #e0e0e0; padding: 2rem 0; margin-top: 3rem;'>
    <div style='display: flex; justify-content: space-between; align-items: center; color: #666666; font-size: 0.875rem;'>
        <div>
            <p style='margin: 0; font-weight: 600; color: #000000;'>Review Analysis Dashboard</p>
            <p style='margin: 0.25rem 0 0 0;'>Total Reviews Analyzed: <strong style='color: #0077b5;'>{:,}</strong></p>
        </div>
        <div style='text-align: right;'>
            <p style='margin: 0;'>Powered by Streamlit & Plotly</p>
            <p style='margin: 0.25rem 0 0 0; font-size: 0.75rem;'>Professional Analytics Platform</p>
        </div>
    </div>
</div>
""".format(len(df)), unsafe_allow_html=True)

