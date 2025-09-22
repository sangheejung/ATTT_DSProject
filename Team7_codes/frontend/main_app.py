import streamlit as st
from streamlit_option_menu import option_menu
from streamlit_extras.switch_page_button import switch_page

import email, smtplib, ssl
from email import encoders
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from PIL import Image
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import numpy as np

import os
from report import report_generation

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
        }
    )
    if selected == "Insights":
        switch_page("insights")
    if selected == "Chatbot":
        switch_page("chatbot")

st.title('AI Tech Trends Tracking & Forecast')
st.markdown("""
<style>
h1 {
    text-align: center;
	color: skyblue;
    background-color: navy;
}
</style>
""", unsafe_allow_html=True)

st.header("What’s New and Promising in Artificial Intelligence?")
st.subheader("Exploring Key AI Technologies and Trends Shaping the Present and Future of Industries and Society")
st.write("Recent advancements in artificial intelligence (AI) have significantly reshaped various industries and societal interactions.")    
st.write("To stay ahead of the curve and identify newly emerging AI technologies before they boom in the industry, \
        it is crucial to adopt a multi-faceted approach that involves the analysis of academic research, industry news, \
        and insights from thought leaders captured in blog posts and articles.")
st.write("Our team has implemented this approach, \
        and our clients will be able to quickly and easily gain insights into AI technology advancements through our reports.")

# Create some sample text
text = "AGI, AutonomicSystems, CloudAIServices, CompositeAI, \
    ComputerVision, DataCentricAI, EdgeAI, AITRiSM, OperationalAISystems, AISimulation, CausalAI, NeuroSymbolicAI, \
    MultiagentsSystems, NeuromorphicComputing, ModelOps, KnowledgeGraphs, FoundationModels, ResponsibleAI, PromptEngineering, \
    GenerativeAI, DecisionIntelligence, SmartRobots, FirstPrincipleAI, SyntheticData, DataLabelingandAnnotations, IntelligentApplications \
    AIMakerandTeachingKits"
icon = Image.open('images/speed.png')

mask = Image.new("RGB", icon.size, (255,255,255))
mask.paste(icon,icon)
mask = np.array(mask)

# Create and generate a word cloud image:
wc = WordCloud(font_path='/Users/jinkwanjang/Library/Fonts/NanumSquareL.ttf',
                width=1600, height=800,
                mask=mask)
wordcloud = wc.generate(text)

# Display the generated image:
fig = plt.figure(figsize=(20,10), facecolor='k')
plt.axis("off")

def grey_color_func(word, font_size, position, orientation, random_state=None, **kwargs):
    return("hsl(291,68%%, %d%%)" % np.random.randint(60,100))

plt.tight_layout(pad=0)
plt.imshow(wordcloud.recolor(color_func=grey_color_func), interpolation='bilinear')
plt.show()
st.pyplot(fig)
plt.savefig("wordcloud.png")
# st.image('images/wordcloud.png')

col1, col2 = st.columns([6,4])

with col1:
    st.header("Insights of Our Report :page_facing_up:")
    st.subheader("Future Catalysts for Innovation in AI Technologies")
    st.write("Our goal is to identify and introduce AI technologies and related startups that will drive innovation in the future. \
              We provide essential information that allows our clients to quickly understand and keep up with emerging AI technologies \
              that are just starting to gain attention, before an industrial boom occurs.")
    st.subheader("Hype Cycle Analysis for Discerning Trends in AI Techs")
    st.write("Our integrative analysis of AI technologies, visualized using the Gartner Hype Cycle™ framework, identifies innovations and techniques \
             that promise significant, transformational benefits. It also addresses the limitations and risks of these systems. \
            AI strategies should prioritize investments based on the most credible and impactful cases.")


with col2:
    # Sending Emails
    # Taking inputs
    name = "Sanghee Jung"
    position = "Marketing Director"
    company_name = "ATTT"
    company_website = "www.ATTT.com"
    sender_email = 'aitechtrendforecast@gmail.com'
    firstname = st.text_input(r'$\textsf{\small First name*}$')
    lastname = st.text_input(r'$\textsf{\small Last name*}$')
    fullname = firstname + ' ' + lastname
    org = st.text_input(r'$\textsf{\small Organization*}$')
    receiver_email = st.text_input(r'$\textsf{\small Subscribe to the Latest AI Tech Trends: Unlock Future Insights}$', placeholder='Your E-mail Address*')
    subject = 'Thank You for Subscribing to Our Report!'
    body = 'Dear ' + firstname + ' ' + lastname + ',\n' \
            + f"""I hope this message finds you well. We are excited to bring you the latest edition of our AI Tech Trends & Forecast report, a comprehensive overview designed to keep you at the forefront of artificial intelligence developments.\n\nWhat's Inside Our Report:""" \
            + f"""
            - Prediction of Newly Emerging Technologies: Explore new innovations shaping the future of AI. Introduce promising start-ups, news articles, and key papers related to newly emerging key trends.
            - Analysis of AI Technology Keywords for Hype Cycle: Identify the current stage for each AI technology.\n\nThank you for subscribing to our AI Tech Trends & Forecast report. We look forward to continuing to support your interests and endeavors in the exciting world of artificial intelligence.\n\nWarm regards,\n{name}\n{position}\n{company_name}\n{company_website}
            """
    password = 'xzayorhdqemvueel'

    year=2023 # report of 2023 (only for demo/validation)
    filename = f"ATTT{year}_{fullname}.pdf"

    if st.button("Subscribe"):
        try:
            # Create a multipart message and set headers
            message = MIMEMultipart()
            message["From"] = sender_email
            message["To"] = receiver_email
            message["Subject"] = subject

            # Add body to email
            message.attach(MIMEText(body, "plain"))

            report_generation.PDFReport(filename,year,fullname)

            # Open PDF file in binary mode
            with open(filename, "rb") as attachment:
                # Add file as application/octet-stream
                # Email client can usually download this automatically as attachment
                part = MIMEBase("application", "octet-stream")
                part.set_payload(attachment.read())

            # Encode file in ASCII characters to send by email    
            encoders.encode_base64(part)

            # Add header as key/value pair to attachment part
            part.add_header(
                "Content-Disposition",
                f"attachment; filename= {filename}",
            )

            # Add attachment to message and convert message to string
            message.attach(part)
            text = message.as_string()

            # Log in to server using secure context and send email
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
                server.login(sender_email, password)
                server.sendmail(sender_email, receiver_email, text)
            server.quit()

            st.success('Email sent successfully!')
        except Exception as e:
            st.write('')
            #st.error(f"Error: {e}")