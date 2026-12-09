import os
from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langgraph.graph import START, END, StateGraph
from langgraph.graph.message import add_messages
from pydantic import BaseModel
from random import randint
from typing import Annotated

load_dotenv(override=True)

llm_model = os.getenv('model')

llm = ChatOllama(model=llm_model)

# Custom Reducer
def check_positive(existing: int, new: int):
    if new < 0:
        return "Negative"
    else:
        return "Positive"


class ChatState(BaseModel):
    messages: Annotated[list, add_messages] = []
    number: Annotated[int, check_positive] = ''

def chat(state : ChatState):
    res = llm.invoke(state.messages)
    state.messages = res
    state.number = randint(-5, 5)
    print (state.number)
    return state

graph = StateGraph(ChatState)

graph.add_node('chat', chat)
graph.add_edge(START, 'chat')
graph.add_edge('chat', END)

final_graph = graph.compile()

response = final_graph.invoke({'messages': [{"role": "user", "content": "Hello Buddy, How are you"}]})


print(response)