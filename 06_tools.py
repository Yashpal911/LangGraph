
import os
import requests
from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from pydantic import BaseModel
from typing import Annotated
from langgraph.graph.message import add_messages
from langgraph.graph import START, END, StateGraph
from langgraph.prebuilt import tools_condition, ToolNode

load_dotenv()

llm = ChatOllama(model=os.getenv('model'))

weather_api = os.getenv('weather')


@tool
def weather_tool(city: str):
    """Get current weather information for a city."""

    api_req = requests.get(
        f'https://api.weatherapi.com/v1/current.json',
        params={
            'key': weather_api,
            'q': city
        },
        timeout=10
    )

    if api_req.status_code == 200:
        return api_req.json()

    return f"Unable to find details for {city}"


@tool
def calculator(expression: str):
    """Calculate a mathematical expression."""
    return eval(expression)


all_tools = [calculator, weather_tool]

llm_with_tools = llm.bind_tools(all_tools)


class ActiveState(BaseModel):
    messages: Annotated[list, add_messages] = []


def chat_bot(state: ActiveState):
    res = llm_with_tools.invoke(state.messages)
    return {"messages": [res]}


tools = ToolNode(all_tools)


graph = StateGraph(ActiveState)

graph.add_node('chat', chat_bot)
graph.add_node('tools', ToolNode(all_tools))

graph.add_edge(START, 'chat')

graph.add_conditional_edges(
    'chat',
    tools_condition
)

graph.add_edge('tools', 'chat')
graph.add_edge('chat', END)

final_graph = graph.compile()


response = final_graph.invoke({
    'messages': [
        {
            'role': 'user',
            'content': 'What is the weather report of Ludhiana'
        }
    ]
})

for msg in response['messages']:
    msg.pretty_print()
