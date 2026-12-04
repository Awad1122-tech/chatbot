import streamlit as st
from langgraph_backend import chatbot
from langchain_core.messages import HumanMessage


# Sesssion_state -> dict

# session_state is a dictionary itself, but the beautiful thing about session state is that, when you enter, things inside session_state are not erased.
# it only erased when you refresh from the ui terminal of streamlit

config = 'thread_id-1' 

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []


# Loading the conversation histoy
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
         st.text(message['content'])
     

user_input = st.chat_input('Type here')

if user_input:

    # first add the message to the message history
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):     # Role is 'user'
        st.text(user_input)


    response = chatbot.invoke({'messages': [HumanMessage(content=user_input)]}, config=config)
    ai_message = response['messages'][-1].content
    # first add the message to the message history
    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})
    with st.chat_message('assistant'):         # Role is 'Assistant'
        st.text(ai_message)
