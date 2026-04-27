import streamlit as st
import pandas as pd
import plotly.express as px

# Set page to Dark Mode and hide sidebar by default
st.set_page_config(page_title="Goalmath | Pro Analytics", layout="wide", initial_sidebar_state="collapsed")

# FORCE PERMANENT DARK MODE VIA CSS
st.markdown("""
    <style>
    /* Main Background */
    .stApp {
        background-color: #0e1117;
        color: #fafafa;
    }
    /* Metric Cards */
    div[data-testid="stMetric"] {
        background-color: #161b22;
        border: 1px solid #30363d;
        padding: 15px;
        border-radius: 12px;
    }
    [data-testid="stMetricValue"] {
        color: #00ffcc !important;
    }
    /* Hide Plotly Modebar globally */
    .modebar {
        display: none !important;
    }
    </style>
    """, unsafe_allow_html=True)

@st.cache_data
def fetch_pl_data():
    url = "https://raw.githubusercontent.com/vaastav/Fantasy-Premier-League/master/data/2023-24/players_raw.csv"
    df = pd.read_csv(url)
    df['full_name'] = df['first_name'] + " " + df['second_name']
    df['value_m'] = df['now_cost'] / 10
    df['gm_index'] = ((df['total_points'] / df['value_m']) * 5).round(1)
    return df

try:
    data = fetch_pl_data()
    
    st.title("⚽ GOALMATH // ANALYTICS")
    st.caption("Professional Scouting Index | Premier League 23/24")
    
    # Clean Search Bar
    selected_player = st.selectbox("SELECT PLAYER", data['full_name'].sort_values())
    p = data[data['full_name'] == selected_player].iloc[0]

    st.divider()

    # KPI Row
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("GOALMATH INDEX", f"{p['gm_index']}%")
    m2.metric("MARKET VALUE", f"£{p['value_m']}M")
    m3.metric("TOTAL POINTS", int(p['total_points']))
    m4.metric("PPG", p['points_per_game'])

    st.write("##")

    col_chart, col_brief = st.columns([2, 1])

    with col_chart:
        st.subheader("Performance Breakdown")
        
        # Prepare Data
        viz_df = pd.DataFrame({
            'Stat': ['Influence', 'Creativity', 'Threat', 'ICT Index'],
            'Score': [float(p['influence'])/10, float(p['creativity'])/10, float(p['threat'])/10, float(p['ict_index'])/10]
        })
        
        # Chart with NO modebar and permanent dark styling
        fig = px.bar(viz_df, x='Score', y='Stat', orientation='h',
                     text_auto='.1f', color='Score',
                     color_continuous_scale='Tealgrn', # Matches the Neon vibe
                     range_x=[0, 100], template="plotly_dark")
        
        fig.update_layout(
            showlegend=False,
            coloraxis_showscale=False,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=0, r=20, t=20, b=20),
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=False)
        )
        
        # config={'displayModeBar': False} hides the zoom/pan icons permanently
        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

    with col_brief:
        st.subheader("Scouting Brief")
        st.write(f"**Club ID:** {p['team']}")
        st.write(f"**Minutes:** {p['minutes']}")
        st.write(f"**Goals:** {p['goals_scored']} | **Assists:** {p['assists']}")
        
        # Efficiency Progress
        eff = min(float(p['gm_index']), 100.0) / 100.0
        st.progress(eff, text=f"Efficiency Rating: {p['gm_index']}%")
        
        if p['gm_index'] > 100:
            st.success("💎 Elite Value Target")
        elif p['gm_index'] > 50:
            st.info("✅ Solid Performer")

except Exception as e:
    st.error("Live feed connection error.")