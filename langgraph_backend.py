from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage
from langgraph.graph.message import add_messages
from langchain_groq import ChatGroq
from langgraph.checkpoint.memory import MemorySaver   # store data/ conversation in RAM
from dotenv import load_dotenv

load_dotenv()



llm = ChatGroq(model="openai/gpt-oss-120b")


# State

class basic_chatstate(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]    # add_messages is reducer function to avoid overriddes of messages

# node:

def basic_chatnode(state: basic_chatstate):

    
    messages = state['messages']
    
    response = llm.invoke(messages)
    
    return {'messages': [response]}


    

# defining graph
checkpointer = MemorySaver()
graph = StateGraph(basic_chatstate)

# add nodes
graph.add_node("basic_chatnode", basic_chatnode)


# add edges

graph.add_edge(START, "basic_chatnode")
graph.add_edge("basic_chatnode", END)


# compiling graph
chatbot = graph.compile(checkpointer=checkpointer)

# ----------------------------------




"""

################################################################                streaming               ####################################################################

# Here we are looping on generator object

# In streaming we have two thing message_chunk and meta_data

for message_chunk, metadata in  chatbot.stream(                                                        # stream is the genertator object
    {'messages': [HumanMessage(content='what is the recipe to make pasta')]},   # initial_state
    config = {'configurable': {'thread_id': 'thread-1'}},                       # config
    stream_mode = "messages"                                                    # stream mode

):
    if message_chunk.content:
        print(message_chunk.content, end=" ", flush=True)




"""











































"""


thread_id = '1'

while True:

    user_message = input('Type here: ')

    print('User:', user_message)

    if user_message.strip().lower() in ['exit', 'quit', 'bye']:
        break

    config = {'configurable': {'thread_id': thread_id}}
    response = chatbot.invoke({'messages': [HumanMessage(content=user_message)]}, config=config)
    print('AI:', response['messages'][-1].content)

    
    
    """