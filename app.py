"""
Traffic Simulation Web App - Streamlit Version
Run: streamlit run app.py
"""

import streamlit as st
import random
import pandas as pd
import matplotlib.pyplot as plt
from traffic_sim import Intersection

st.set_page_config(page_title="Traffic Simulator", layout="wide")

st.title("🚦 Traffic Intersection Simulator")
st.markdown("### COM427 - Simulation and Modelling | Group 2")

col1, col2 = st.columns(2)

with col1:
    st.subheader("⚙️ Simulation Controls")
    
    arrival_rate = st.slider("Car arrival rate", 0.1, 0.8, 0.3, 0.05)
    control_strategy = st.selectbox("Control strategy", ["fixed", "adaptive"])
    green_duration = st.slider("Green light duration (seconds)", 10, 60, 30)
    duration = st.slider("Simulation duration (seconds)", 50, 300, 100)
    
    if st.button("▶️ Run Simulation", type="primary"):
        with st.spinner("Running simulation..."):
            sim = Intersection(arrival_rate, control_strategy, green_duration)
            sim.run(duration, verbose=False)
            stats = sim.get_statistics()
            
            st.session_state['results'] = sim
            st.session_state['stats'] = stats
            st.success("✅ Simulation complete!")

with col2:
    st.subheader("📊 Quick Stats")
    if 'stats' in st.session_state:
        stats = st.session_state['stats']
        col_a, col_b, col_c = st.columns(3)
        col_a.metric("Cars Served", stats['total_cars_served'])
        col_b.metric("Avg Wait", f"{stats['avg_wait_time']:.1f}s")
        col_c.metric("Max Wait", f"{stats['max_wait_time']:.1f}s")

# Results section
if 'results' in st.session_state:
    st.subheader("📈 Results")
    
    sim = st.session_state['results']
    
    # Queue length plot
    fig, ax = plt.subplots(figsize=(10, 5))
    for lane in ['N', 'S', 'E', 'W']:
        ax.plot(sim.time_history, sim.queue_history[lane], label=f'{lane} lane', linewidth=1.5)
    ax.set_xlabel('Time (seconds)')
    ax.set_ylabel('Queue Length (cars)')
    ax.set_title('Queue Lengths Over Time')
    ax.legend()
    ax.grid(True, alpha=0.3)
    st.pyplot(fig)
    
    # Statistics table
    st.subheader("📋 Detailed Statistics")
    stats = st.session_state['stats']
    
    col1, col2 = st.columns(2)
    with col1:
        st.write("**Overall Performance**")
        st.write(f"- Total cars served: {stats['total_cars_served']}")
        st.write(f"- Average waiting time: {stats['avg_wait_time']:.2f}s")
        st.write(f"- Maximum waiting time: {stats['max_wait_time']:.2f}s")
    
    with col2:
        st.write("**Per-Lane Average Wait**")
        for lane, wait in stats['avg_wait_by_lane'].items():
            st.write(f"- {lane} lane: {wait:.2f}s")

st.markdown("---")
st.markdown("*Developed for COM427 - Simulation and Modelling*")