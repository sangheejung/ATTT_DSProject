import streamlit as st
from streamlit_option_menu import option_menu
from streamlit_extras.switch_page_button import switch_page
from openai import OpenAI

import os
import sys
import time
from typing import List, Optional

class PDFAssistant:
    """
    A class to interact with the OpenAI API to create an assistant for answering questions based on a PDF file.

    Attributes:
        client (OpenAI): Client for interacting with OpenAI API.
        assistant_id (Optional[str]): ID of the created assistant. None until an assistant is created.
    """
    def __init__(self) -> None:
        """
        Initializes the PDFAssistant with the API key from environment variables.
        """
        api_key = ''
        if api_key is None:
            raise ValueError("API Key not found in environment variables")
        self.client = OpenAI(api_key=api_key)
        self.assistant_id: Optional[str] = None

    def upload_file(self, filename: str) -> None:
        """
        Uploads a file to the OpenAI API and creates an assistant related to that file.

        Args:
            filename (str): The path to the file to be uploaded.
        """
        file = self.client.files.create(
            file=open(filename, 'rb'),
            purpose="assistants"
        )

        assistant = self.client.beta.assistants.create(
            name="PDF Helper",
            instructions="You are my assistant who can answer questions from the given pdf",
            tools=[{"type": "file_search"}],
            model="gpt-4-1106-preview",
            file_ids=[file.id]
        )
        self.assistant_id = assistant.id

    def get_answers(self, question: str) -> List[str]:
        """
        Asks a question to the assistant and retrieves the answers.

        Args:
            question (str): The question to be asked to the assistant.

        Returns:
            List[str]: A list of answers from the assistant.

        Raises:
            ValueError: If the assistant has not been created yet.
        """
        if self.assistant_id is None:
            raise ValueError("Assistant not created. Please upload a file first.")

        thread = self.client.beta.threads.create()

        self.client.beta.threads.messages.create(
            thread_id=thread.id,
            role="user",
            content=question
        )

        run = self.client.beta.threads.runs.create(
            thread_id=thread.id,
            assistant_id=self.assistant_id
        )

        while True:
            run_status = self.client.beta.threads.runs.retrieve(thread_id=thread.id, run_id=run.id)
            time.sleep(10)
            if run_status.status == 'completed':
                messages = self.client.beta.threads.messages.list(thread_id=thread.id)
                break
            else:
                time.sleep(2)

        return [message.content[0].text.value for message in messages.data if message.role == "assistant"]

if __name__ == "__main__":
    filename = "ATTT2023_Jinkwan Jang.pdf"

    # while True:
    #       question = input("Enter your question (or type 'exit' to quit): ")
    #       if question.lower() in ['exit', 'quit']:
    #         break

    #       answers = client.get_answers(question)
    #       for answer in answers:
    #           print(answer)
    
    st.set_page_config(page_title="Chatbot", page_icon=":star2:", layout="wide", initial_sidebar_state="collapsed")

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
            default_index=2
        )
        if selected == "Home":
            switch_page("main_app")
        if selected == "Insights":
            switch_page("insights")
        
    # title
    st.header("Chatbot Service for Our Report :page_facing_up:")

    question = st.chat_input("Message Anything about Our Report...")

    if question is not None:
        client = PDFAssistant()
        client.upload_file(filename)
        try:
             # set message list(initialization)
            if "messages" not in st.session_state:
                st.session_state.messages = []
                
            # if history of chat exists, show all the contents and specify who says each content
            for message in st.session_state.messages:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])
            
            # show current user's question & store after past chats
            with st.chat_message("user"):
                st.markdown(question)
                st.session_state.messages.append({"role": "user", "content": question})
            
            with st.chat_message("assistant"):
                message_placeholder = st.empty()
                answers = ""
                answers = client.get_answers(question)
                for answer in answers:
                    message_placeholder.markdown(answer + "▌")
                message_placeholder.markdown(answers)
        
        except ValueError as e:
            st.error(str(e))