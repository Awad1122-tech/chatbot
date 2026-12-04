# Streaming: In place of invoke, we will call .stream and streaming use the concpet of generator
# To get the o/p of generator, we loop on it.


import os
from langsmith import traceable

import streamlit as st
from langgraph_backend import chatbot
from langchain_core.messages import HumanMessage
import uuid                                             # with the help of uuid we can generate random thread id
from langgraph_database_backend import chatbot, retrieve_all_threads


# os.environ['LANGCHAIN_PROJECT'] = 'UPSC'  # This name will override, the project name in .env

# *********************************************************** utility function **********************************************************************

# This function is for generting random thread id
def generate_thread_id():
    thread_id = uuid.uuid4()
    return thread_id


def reset_chat():
    thread_id = generate_thread_id()                 # generate new thread_id for a new chat
    st.session_state['thread_id'] = thread_id        # save that new thread_id in session state
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []         # clear UI


def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)


def load_conversation(thread_id):
    return chatbot.get_state(config={'configurable' : {'thread_id': thread_id}}).values.get('messages', [])


# Sesssion_state -> dict

# session_state is a dictionary itself, but the beautiful thing about session state is that, when you enter, things inside session_state are not erased.
# it only erased when you refresh from the ui terminal of streamlit

# ********************************************************* Session Setup ********************************************************************

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []


if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()


if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = retrieve_all_threads()


add_thread(st.session_state['thread_id'])


# **************************************************************  Sidebar UI  ************************************************************************

st.sidebar.title('LangGraph Chatbot')

if st.sidebar.button('New Chat'):  # if new chat button is clicked then ca;ll reset chat function
    reset_chat()

st.sidebar.header('My Conversation')

for thread_id in st.session_state['chat_threads'][::-1]:   # displaying all thread id
    if st.sidebar.button(str(thread_id)):
        st.session_state['thread_id'] = thread_id
        messages = load_conversation(thread_id)

        temp_messages = []

        for msg in messages:
            if isinstance(msg, HumanMessage):
                role='user'
            else:
                role='assistant'
            temp_messages.append({'role':role, 'content': msg.content})

        st.session_state['message_history'] = temp_messages


# ***************************************************************  Main UI  ***************************************************************************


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


    # CONFIG = {'configurable' : {'thread_id': st.session_state['thread_id']}}

    CONFIG = {
        "configurable": {"thread_id": st.session_state["thread_id"]},
        "metadata": {
            "thread_id": st.session_state["thread_id"]
        },
        "run_name": "chat_turn"
    }


    # first add the message to the message history
    with st.chat_message('assistant'):         # Role is 'Assistant'

        ai_message = st.write_stream(
            message_chunk.content for message_chunk, metadat in chatbot.stream(             # The generator object is this part inside write_stream(...) 
                {'messages': [HumanMessage(content=user_input)]},                           # initial_state
                config = CONFIG,                                                             # config
                stream_mode = "messages"                                                    # stream mode

            )
        )

    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})



# In write_stream we pass the generator, write_stream handle all the UI part
# write_stream(generator_obj)

# .stream(...) returns a generator object, which yields (message_chunk, metadata)

