from dotenv import load_dotenv
import os
from langchain_ollama import ChatOllama
from langgraph.graph import StateGraph, START, END
from pydantic import BaseModel 

load_dotenv()

llm_model = os.getenv("model")
llm = ChatOllama(model = llm_model)

class TicketState(BaseModel):
    query: str = ''
    category: str = ''
    response: str = ''

def routing(state:TicketState):
    return state.category

def classify(state: TicketState):
    messages = [
        {
            'role': 'system',
            'content': """
            You are a customer support ticket classifier.

            Classify the customer's query into exactly one category:

            1. payment_related:
               Payment failure, payment methods, transactions,
               double payment, or billing issues.

            2. return_refund_related:
               Product returns, refund requests, replacement,
               or money-back requests.

            3. status_related:
               Order tracking, delivery status, shipping updates,
               or order progress.

            Return ONLY the category name.
            """
        },
        {
            'role': 'user',
            'content': state.query
        }
    ]
    result = llm.invoke(messages).content

    allowed_categories = [
        'payment_related',
        'return_refund_related',
        'status_related'
    ]

    if result not in allowed_categories:
        result = 'general'

    state.category = result

    return state

def handle_payment(state:TicketState):
    state.response = "Payment Realted Issue Resolved"
    return state

def handle_refund(state:TicketState):
    state.response = "Refund Realted Issue Resolved"
    return state

def handle_status(state:TicketState):
    state.response = "Status Realted Issue Resolved"
    return state


def fallback(state:TicketState):
    state.response = "Sorry We can't help"
    return state


graph = StateGraph(TicketState)

graph.add_node('classify', classify)
graph.add_node('payment', handle_payment)
graph.add_node('refund', handle_refund)
graph.add_node('status', handle_status)
graph.add_node('fallback', fallback)

graph.add_edge(START, 'classify')
graph.add_conditional_edges('classify', routing, {
    'payment_related': 'payment',
    'return_refund_related' : 'refund',
    'status_related' : 'status',
    "general" : 'fallback'
})

graph.add_edge('payment', END)
graph.add_edge('refund', END)
graph.add_edge('status', END)
graph.add_edge('fallback', END)

final_graph = graph.compile()

query = input("User: ")

res = final_graph.invoke({"query": query})


print(res['response'])