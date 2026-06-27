from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from src.graph.routing import route_after_rq1
from src.graph.state import MessagesState

from src.nodes.rq1_retrieval import rq1_agent
from src.nodes.rq2_retrieval import rq2_agent
from src.nodes.orchestrator import orchestrator
from src.nodes.reformulator import reformulator
from src.nodes.formatter_retrieval import rq2_formatter_agent


workflow = StateGraph(MessagesState)

#Nodes

workflow.add_node("rq1", rq1_agent)
workflow.add_node("rq2", rq2_agent)
workflow.add_node("formatter", rq2_formatter_agent)
workflow.add_node("reformulator",reformulator)
#Edges

workflow.add_edge(START, "rq1")


workflow.add_conditional_edges(
    "rq1",
    route_after_rq1,
{
        "rq2": "rq2",
        "reformulator": "reformulator"
    }
)

workflow.add_edge("reformulator", "rq1" )
workflow.add_edge("rq2", "formatter")
workflow.add_edge("formatter",END)

graph = workflow.compile()
