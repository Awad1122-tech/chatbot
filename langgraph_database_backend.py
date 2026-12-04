from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage
from langgraph.graph.message import add_messages
from langchain_groq import ChatGroq
from langgraph.checkpoint.sqlite import SqliteSaver             # Sqlite: database for small deploymenyts, langgraph.checkpoint.sqlite is a module, SqliteSaver is a class defined inside that module
from dotenv import load_dotenv
import sqlite3                                                  # with the help of sqlite3, we form sqlite databases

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



"""
sqlite3 creates the connection to the database file (conn), and SqliteSaver(conn) uses that 
connection to save LangGraph's checkpoints into it. So sqlite3 provides the database and 
SqliteSaver does the saving for LangGraph.

"""

conn = sqlite3.connect(database='chatbot.db', check_same_thread=False)    # .connect is a function and here we provide twio things: First, the name of database and second. the check_same_thread

# checkppointer
checkpointer = SqliteSaver(conn)    # conn is an object

# defining graph
graph = StateGraph(basic_chatstate)

# add nodes
graph.add_node("basic_chatnode", basic_chatnode)


# add edges

graph.add_edge(START, "basic_chatnode")
graph.add_edge("basic_chatnode", END)


# compiling graph
chatbot = graph.compile(checkpointer=checkpointer)

# Extracting number of threads (unique threads via set())

def retrieve_all_threads():
    all_threads = set()
    for checkpoint in checkpointer.list(None):  # for b/c checkpointer.list(None) return generator object
        all_threads.add(checkpoint.config['configurable']['thread_id'])

    return list(all_threads)