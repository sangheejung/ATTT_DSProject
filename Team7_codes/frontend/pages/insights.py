import streamlit as st
from streamlit_option_menu import option_menu
from streamlit_extras.switch_page_button import switch_page

st.set_page_config(layout="wide", initial_sidebar_state="collapsed")

with st.container():
    selected = option_menu(
        menu_title=None,
        options=["Home", "Insights", 'Chatbot', 'About Us'],
        icons=['house', 'lightbulb', 'robot', 'people'],
        menu_icon="cast",
        orientation="horizontal",
        styles={
            "nav-link": {"text-align": "center", "--hover-color": "#000",},
            "nav-link-selected": {"background-color": "#08c7b4"},
        },
        default_index=1
    )
    if selected == "Home":
        switch_page("main_app")
    if selected == "Chatbot":
        switch_page("chatbot")

st.header("Insights of Our Report :page_facing_up:")
st.write("Our final goal is to produce a complete industry report that provides industrial analysis along with both short-term and long-term predictions for key AI technologies.")
st.write("In Section 1, we survey recently acclaimed technologies, focusing on short-term predictions.")
st.write("In Section 2, we emphasize long-term predictions while showcasing hype cycle graphs for various AI technologies.")

st.subheader("Section 1: Future Catalysts for Innovation in AI Technologies", divider='rainbow')
st.write("To develop methods for detecting emerging papers across various fields, in-depth analysis of the trends and behaviors of paper citations was conducted.")
st.write("It is important to consider not only the absolute number of citations but also how these trends have changed over time.")
st.subheader(r'$\textsf{\small Two-Step Filtering Process for AI Papers}$')
col_left1, col_right1 = st.columns([5,5])
with col_left1:
    st.image('images/citation.png')
with col_right1:
    st.write(r'$\textsf{\small Step 1: Assessing Impact through Citation Count}$')
    st.write("This process first utilizes the absolute number of recent citations and then filters based on the average growth rate of citations over the past years.")

col_left2, col_right2 = st.columns([5,5])
with col_left2:
    st.image('images/clustering.png')
with col_right2:
    st.write(r'$\textsf{\small Step 2: Clustering with Paper Embedding Vectors}$')
    st.write("Another important point to consider is addressing the disparities between different fields. This is particularly important because newly emerging fields may have fewer citations than previously existing fields, so their rising importance can be under-represented. \
             Therefore, the SPECTER* paper embedding model was used to find embeddings for each paper based on its title and abstract, and K-means clustering was applied to identify clusters of papers by fields.")
st.write("This approach is dedicated to discovering research papers that not only introduce new AI technology keywords but also possess the potential to significantly impact the field.")
st.write('*_Cohan, A., Feldman, S., Beltagy, I., Downey, D., & Weld, D. S. (2020). SPECTER: Document-level representation learning using citation-informed transformers. arXiv preprint arXiv:2004.07180._')



st.subheader("Section 2: Hype Cycle Analysis for Discerning Trends in AI Techs", divider='rainbow')
st.subheader(r'$\textsf{\small Understanding Hype Cycle Positions}$')
st.markdown("<img src='https://upload.wikimedia.org/wikipedia/commons/thumb/b/bf/Hype-Cycle-General.png/640px-Hype-Cycle-General.png' width=700 style='display: block; margin: 0 auto;'>" , unsafe_allow_html=True)
st.write('#')
st.write("The Hype Cycle is a graphical representation that depicts the maturity, adoption, and social application of specific technologies. It consists of five phases, each representing a different stage in a technology's development to help understand its current state. \
          We periodically update the Hype Cycle in our report to include both existing AI technologies and the newly emerging AI technologies identified in Section 1.")

st.subheader(r'$\textsf{\small Trend and Sentiment Analysis for each emerging AI Tech}$')
st.image('images/analysis.png')
st.write("To assess the current stage of each AI technology, we perform both keyword frequency analysis and comprehensive sentiment analysis of news articles and blog posts.")