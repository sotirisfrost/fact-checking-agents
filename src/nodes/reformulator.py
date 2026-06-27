from langchain_core.messages import SystemMessage, HumanMessage
from src.core.llm import llm
from src.mcp.models.rq2_data import Reformulator
from src.graph.state import MessagesState
async def reformulator( state: MessagesState) -> MessagesState:
    model = llm(temperature=0.0).with_structured_output(Reformulator)

    reformulator_prompt = [

        SystemMessage(content=("""

        Your job is to take a general claim and break it into a list of sub-questions (atomic factual subclaims). Each sub-question:
            • Must be independently verifiable.
            • Must focus on a single factual assertion.
            • Must not add new information not implied by the original claim.
            • Provide only three subclaims 
        """)
        ),
        HumanMessage(content= state.claim),
        ]

    reformulator_response = await model.ainvoke(reformulator_prompt)
    state.reformulator_claims = reformulator_response.subclaims

    return state