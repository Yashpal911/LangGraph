from langchain_groq import ChatGroq
from dotenv import load_dotenv
from pydantic import BaseModel
from langgraph.graph import StateGraph, END, START
from langgraph.checkpoint.memory import InMemorySaver
import time

load_dotenv()

llm = ChatGroq(model='openai/gpt-oss-20b')

class ProductState(BaseModel):
    product : str = ""
    specification : str = ''
    reviews : str = ''
    price : str = ''
    final_report : str =  ''

def research_product(state:ProductState):
    res = llm.invoke(f'You are a tech expert, Generate product specifications for the product {state.product}, main main specificaitons not soo much').content
    time.sleep(3)
    return {"specification": res}

def get_reviews(state:ProductState):
    res = llm.invoke(f'You are a tech expert, Generate fictional customer reviews for the product {state.product},  not soo much').content
    time.sleep(3)
    return {"reviews": res}

def check_price(state:ProductState):
    res = llm.invoke(f'You are a tech expert, Generate fictional price for the product {state.product}, only tell pricing not explaination').content
    time.sleep(3)
    return {'price': res}

def generate_reports(state:ProductState):
    res = llm.invoke(f'You are a tech expert, based on the product: {state.product},its specification: {state.specification}, its reviews: {state.reviews}, and price: {state.price}, Generate a report, make it shorter max 3-4 lines').content
    state.final_report = res
    return state

graph = StateGraph(ProductState)

graph.add_node('research', research_product)
graph.add_node('review', get_reviews)
graph.add_node('price', check_price)
graph.add_node('report', generate_reports)

# Simple Sequential
# graph.add_edge(START, 'research')
# graph.add_edge('research', 'review')
# graph.add_edge('review', 'price')
# graph.add_edge('price', 'report')
# graph.add_edge('report', END)


#Parallel Execution
graph.add_edge(START, 'research')
graph.add_edge(START, 'review')
graph.add_edge(START, 'price')
graph.add_edge('research', 'report')
graph.add_edge('review', 'report')
graph.add_edge('price', 'report')
graph.add_edge('report', END)



final_graph = graph.compile(checkpointer=InMemorySaver())

config= {
    'configurable': {
        'thread_id': 'abc'
    }
}

start = time.time()
response = final_graph.invoke({'product':'iphone 17'}, config)
end = time.time()
total_time = round(end - start, 2)

print(response['final_report'])
print('\\n-------\\n')
print('time taken: ', total_time)
