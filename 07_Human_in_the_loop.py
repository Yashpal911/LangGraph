import os
from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from pydantic import BaseModel
from langgraph.types import interrupt, Command
from langgraph.graph import START, END, StateGraph
from langgraph.checkpoint.memory import InMemorySaver

load_dotenv()

llm = ChatOllama(model=os.getenv('model'))

class OrderState(BaseModel):
    item:str = ''
    price:float = 0.0
    human_res: bool = False
    res:str = ''

def order_detail(state: OrderState):

    response = interrupt(
        "Do you want to proceed? Reply Y/N. Y for Yes, N for No."
    )

    state.human_res = response.lower() == 'y'

    return state

def order_placed(state:OrderState):
    state.res = "Order Placed Successfully"
    return state

def order_cancel(state:OrderState):
    state.res = "Order Cancelled"
    return state

def routing(state: OrderState):
    return 'proceed' if state.human_res else 'cancel'


item = input("Enter product name: ")
price = float(input("Enter product price: "))


graph = StateGraph(OrderState)

graph.add_node('detail', order_detail)
graph.add_node('proceed', order_placed)
graph.add_node('cancel', order_cancel)

graph.add_edge(START, 'detail')
graph.add_conditional_edges('detail', routing, {
    "proceed" : "proceed",
    'cancel': 'cancel'
})
graph.add_edge('proceed', END)
graph.add_edge('cancel', END)


final_graph= graph.compile(checkpointer=InMemorySaver())


config = {
    "configurable": {
        "thread_id": "order_1"
    }
}

result = final_graph.invoke(
    OrderState(item=item, price=price),
    config
)


approval = input("Approve this order? (Y/N): ")

result = final_graph.invoke(
    Command(resume=approval),
    config
)

print(result)