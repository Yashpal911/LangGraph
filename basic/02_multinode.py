from random import randint
from langgraph.graph import START, END, StateGraph
from pydantic import BaseModel


class randomNumber(BaseModel):
    number: int = ''
    comment: str = ''

def score(state: randomNumber):
    state.number = randint(1,10)
    return state

def commentor(state: randomNumber):
    if state.number > 6:
        state.comment = 'Good'
    else:
        state.comment = "Needs Improvement"

    return state

graph = StateGraph(randomNumber)

graph.add_node('score' , score)
graph.add_node('comment', commentor)

graph.add_edge(START, "score")
graph.add_edge("score","comment")
graph.add_edge("comment",END)

final_graph = graph.compile()

res = final_graph.invoke({})

print(res)