from src.graph.state import MessagesState

def route_after_rq1(state: MessagesState) -> str:

    if not state.rq1_results and not state.reformulator_claims:
        return "reformulator"
    return "rq2"