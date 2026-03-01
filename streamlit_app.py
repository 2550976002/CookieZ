"""
CrystalBall for Cities
"""

import streamlit as st

LAYOUT = "wide"

def define_pages():
    data_page = st.Page(
        page="demo_pages/data_loading.py",
        title="Data Loading & Training",
        icon="📂",
    )
    demo_flow_page = st.Page(
        page="demo_pages/demo_flow.py",
        title="Demo Flow",
        icon="📡",
    )
    explore_page = st.Page(
        page="demo_pages/explore_technologies.py",
        title="Technology Exploration",
        icon="🔍",
    )
    viz_page = st.Page(
        page="demo_pages/visualizations.py",
        title="Topic Visualizations",
        icon="📊",
    )

    pg = st.navigation({
        "Topic Analysis": [data_page, demo_flow_page, explore_page, viz_page],
    })
    return pg

def main():
    pg = define_pages()
    st.set_page_config(
        page_title="CrystalBall for Cities",
        layout=LAYOUT,
        initial_sidebar_state="expanded",
        page_icon="🔮",
    )
    pg.run()

if __name__ == "__main__":
    main()
