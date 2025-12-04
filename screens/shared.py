import streamlit as st

def inject_css():
    # Inject some basic CSS styles with pastel green, pink, blue gradients and bold fonts
    st.markdown("""
    <style>
    .merpati-card {
        padding: 1rem;
        border-radius: 0.5rem;
        color: white;
        margin-bottom: 1rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        font-weight: bold;  /* Make font bold */
    }
    /* Updated pastel gradient backgrounds for green, pink, blue */
    .card-yellow { 
        background: linear-gradient(135deg, #f9d976, #f39f86);
    }
    .card-green { 
        background: linear-gradient(135deg, #a8e6cf, #dcedc1);
    }
    .card-purple { 
        background: linear-gradient(135deg, #c1a7e2, #9f86c9);
    }
    .card-pink { 
        background: linear-gradient(135deg, #ff9a9e, #fad0c4);
    }
    /* Additional pastel blue gradient card for dashboard usage */
    .card-blue {
        background: linear-gradient(135deg, #a1c4fd, #c2e9fb);
    }
    /* Quick button default styling */
    .quick-btn {
        color: white;
        padding: 0.5rem 1rem;
        margin-right: 0.5rem;
        border-radius: 0.25rem;
        text-decoration: none;
        display: inline-block;
        font-weight: bold;
        box-shadow: 0 2px 6px rgba(0,0,0,0.15);
        transition: transform 0.1s ease-in-out;
    }
    .quick-btn:hover {
        transform: scale(1.05);
        text-decoration: none;
        color: white;
    }
    /* Pastel color variants for quick buttons */
    .quick-btn.yellow {
        background: linear-gradient(135deg, #f9d976, #f39f86);
    }
    .quick-btn.green {
        background: linear-gradient(135deg, #a8e6cf, #dcedc1);
        color: #333; /* darker text for contrast */
    }
    .quick-btn.purple {
        background: linear-gradient(135deg, #c1a7e2, #9f86c9);
    }
    .quick-btn.pink {
        background: linear-gradient(135deg, #ff9a9e, #fad0c4);
        color: #333;
    }
    .quick-btn.blue {
        background: linear-gradient(135deg, #a1c4fd, #c2e9fb);
        color: #333;
    }
    </style>
    """, unsafe_allow_html=True)

def top_bar():
    st.markdown("""
    <div style="background-color:#007bff; padding: 1rem;">
        <h1 style="color:white; margin:0;">MERPATI Application</h1>
    </div>
    """, unsafe_allow_html=True)

def back_to_dashboard():
    if st.button("Back to Dashboard", key="back_to_dashboard_btn"):
        # Example redirect logic: clear session state or set page to dashboard
        # Adapt this logic as per your app's navigation implementation
        st.experimental_rerun()
