from langchain_ollama import ChatOllama 
from dotenv import load_dotenv
import os
from pydantic import BaseModel
from langgraph.graph.message import add_messages
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import START, END, StateGraph
from typing import Annotated
import sqlite3

load_dotenv()

llm = ChatOllama(model=os.getenv('model'))


db_connection = sqlite3.connect('db.sqlitedb3' ,check_same_thread=False )
sql_memory = SqliteSaver(db_connection)
# sql_memory.setup()

class ActiveState(BaseModel):
    messages:Annotated[list, add_messages] = []

def chat_bot(state:ActiveState):
    res = llm.invoke(state.messages)
    state.messages = res
    return state

graph = StateGraph(ActiveState)

graph.add_node('chat', chat_bot)
graph.add_edge(START, 'chat')
graph.add_edge('chat', END) 

final_graph = graph.compile(checkpointer=sql_memory)

res = final_graph.invoke({'messages':[{'role': 'user', 'content': 'my name is Yashpal'}]},
                         {'configurable':{"thread_id": "abc123"}})


print(res['messages'][-1].content)