# Streaming: In place of invoke, we will call .stream and streaming use the concpet of generator
# To get the o/p of generator, we loop on it.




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




    # first add the message to the message history
    with st.chat_message('assistant'):         # Role is 'Assistant'

        ai_message = st.write_stream(
            message_chunk.content for message_chunk, metadat in chatbot.stream(             # The generator object is this part inside write_stream(...) 
                {'messages': [HumanMessage(content=user_input)]},                           # initial_state
                config = {'configurable': {'thread_id': 'thread-1'}},                       # config
                stream_mode = "messages"                                                    # stream mode

            )
        )

    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})



# In write_stream we pass the generator, write_stream handle all the UI part
# write_stream(generator_obj)

# .stream(...) returns a generator object, which yields (message_chunk, metadata)

