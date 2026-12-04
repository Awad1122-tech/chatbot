import os
import requests
from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langgraph.checkpoint.sqlite import SqliteSaver             # Sqlite: database for small deploymenyts, langgraph.checkpoint.sqlite is a module, SqliteSaver is a class defined inside that module
from dotenv import load_dotenv
import sqlite3                                                  # with the help of sqlite3, we form sqlite databases

load_dotenv()



llm = ChatGroq(model="openai/gpt-oss-120b")


# Tools:

## Tool_1: Search_tool
search_tool = DuckDuckGoSearchRun(region="us-en")



## Tool_2: stock_price_tool
@tool
def get_stock_price(symbol: str) -> dict:
    """
    Fetch latest stock price for a given symbol (e.g. 'AAPL', 'TSLA') 
    using Alpha Vantage with API key in the URL.
    """
    # Alpha Vantage (spelled "Vantage") is a company that provides financial market data through a web API

    api_key = os.getenv("ALPHAVANTAGE_API_KEY")
    url = f"https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={symbol}&apikey={api_key}"
    r = requests.get(url) # requests is a Python library for making HTTP calls and requests.get(url) sends a request to that web address and returns the response
    return r.json()


## Tool_3: Calculator_tool
@tool
def calculator(first_num: float, second_num: float, operation: str) -> dict:
    """
    Perform a basic arithmetic operation on two numbers.
    Supported operations: add, sub, mul, div
    """
    try:
        if operation == "add":
            result = first_num + second_num
        elif operation == "sub":
            result = first_num - second_num
        elif operation == "mul":
            result = first_num * second_num
        elif operation == "div":
            if second_num == 0:
                return {"error": "Division by zero is not allowed"}
            result = first_num / second_num
        else:
            return {"error": f"Unsupported operation '{operation}'"}
        
        return {"first_num": first_num, "second_num": second_num, "operation": operation, "result": result}
    except Exception as e:
        return {"error": str(e)}



# list: all tools combines in a list
tools = [search_tool, get_stock_price, calculator]

llm_with_tools = llm.bind_tools(tools)





# State

class basic_chatstate(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]    # add_messages is reducer function to avoid overriddes of messages



# node:

def basic_chatnode(state: basic_chatstate):

    """LLM node that may answer or request a tool call"""
    
    messages = state['messages']
    response = llm_with_tools.invoke(messages)
    return {'messages': [response]}


tool_node = ToolNode(tools) #  # prebuilt node that runs the tool the LLM asks for and returns the result to the state



"""
sqlite3 creates the connection to the database file (conn), and SqliteSaver(conn) uses that 
connection to save LangGraph's checkpoints into it. So sqlite3 provides the database and 
SqliteSaver does the saving for LangGraph.

"""

# Checkpointer: 
conn = sqlite3.connect(database='chatbot.db', check_same_thread=False)    # .connect is a function and here we provide twio things: First, the name of database and second. the check_same_thread
checkpointer = SqliteSaver(conn)    # conn is an object


# defining graph
graph = StateGraph(basic_chatstate)

# add nodes
graph.add_node("basic_chatnode", basic_chatnode)
graph.add_node("tools", tool_node)


# add edges

graph.add_edge(START, "basic_chatnode")
graph.add_conditional_edges("basic_chatnode",tools_condition) # tools_conditions is prebuilt in langgraph.prebuilt. It's a ready-made routing function for conditional edges. It checks the LLM's last message: if it asks to call a tool, it routes to the "tools" node, and otherwise it routes to END
graph.add_edge('tools', 'basic_chatnode')



# compiling graph
chatbot = graph.compile(checkpointer=checkpointer)

# Extracting number of threads (unique threads via set())

def retrieve_all_threads():
    all_threads = set()
    for checkpoint in checkpointer.list(None):  # for b/c checkpointer.list(None) return generator object
        all_threads.add(checkpoint.config['configurable']['thread_id'])

    return list(all_threads)