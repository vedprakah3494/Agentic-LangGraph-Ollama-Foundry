from asyncio import graph
from typing import TypedDict
from langgraph.graph import END,START,StateGraph

class BMState(TypedDict):
    weight: float
    height: float
    bmi: float

def calculate_bmi(state: BMState) -> BMState:
    state["bmi"] = state["weight"] / (state["height"] ** 2)
    return state
def visualize_graph(graph: StateGraph):
    # This function is a placeholder for graph visualization logic.
    # You can implement visualization using libraries like graphviz or matplotlib.
    print("Graph structure:")
    for node in graph.nodes:
        print(f"Node: {node}")
    for edge in graph.edges:
        print(f"Edge: {edge[0]} -> {edge[1]}")

workflow = StateGraph(BMState)
workflow.add_node("node1", calculate_bmi)

workflow.add_edge(START, "node1")  # Self-loop for demonstration
workflow.add_edge("node1", END)  # Transition to END state

graph = workflow.compile()  # Compile the graph to finalize its structure
result=graph.invoke({"weight": 70, "height": 1.75, "bmi": 0.0})  # Visualize the graph structure
visualize_graph(workflow)  # Call the visualization function
print(result)  # Output the result of the graph execution