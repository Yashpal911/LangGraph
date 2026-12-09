from dotenv import load_dotenv
import os
from langchain_ollama import ChatOllama

load_dotenv()

llm_model = os.getenv("model")
llm = ChatOllama(model = llm_model)


# Creating State Using Pydantic
from pydantic import BaseModel 

class MyState(BaseModel):
    messgaes : str = 'hello'
    isPassed : bool = False

# state = UserState(name="Parteek")


# Building the Graph using LangGraph
from langgraph.graph import StateGraph, START, END


def greet(state: MyState):
    "I am greet node..."
    state.isPassed = True
    return state

graph = StateGraph(MyState)

graph.add_node("greet", greet)

graph.add_edge(START, 'greet')
graph.add_edge('greet', END)

final_graph = graph.compile()


res = final_graph.invoke({"messgaes": "hello"})


print(res)