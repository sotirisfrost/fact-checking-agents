
from langchain.messages import SystemMessage, HumanMessage, AIMessage
from src.core.llm import llm
from src.graph.state import MessagesState
from src.core.settings import Settings
import json


def orchestrator(state: MessagesState):

    raw_input = state.raw_input

    if not raw_input:
        raise ValueError("Please provide a claim")

    model = llm(temperature = 0.0)

    orchestrator_prompt = [

        SystemMessage( content = (""" You are an orchestration agent in a fact-checking system.

        Your jor is the following:
        1. Extract all distinct factual claims from the input text.
        2. Rewrite each claim as a clear, declarative statement
        3. Remove opinions, emotional language, questions, and attributions.

        Rules:
        - Do NOT verify the claim.
        - Do NOT judge whether it is true or false.
        - Output exactly one sentence.
        -If only one claim exists, return a list with one item
        - Output the result as a JSON array of strings


        """)
        ),
        HumanMessage(content = raw_input),
    ]

    response = model.invoke(orchestrator_prompt)

    try:
        claim = json.loads(response.content)
    except json.JSONDecodeError:
        raise ValueError(
            f"Model did not return valid JSON.\nOutput was:\n{response.content}"
        )

    if not isinstance(claim, list):
        raise ValueError("Expected a list of claims")



    return {"claim":claim}