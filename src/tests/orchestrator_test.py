from src.nodes.orchestrator import orchestrator
from src.graph.state import MessagesState


def main():

    print("Enter sentence")

    user_input = input()

    if not user_input:
        print("Enter a valid sentence")
        return

    state = MessagesState(raw_input = user_input)
    result = orchestrator(state)

    print("Claim:")
    for i, claim in enumerate(result["claim"], start=1):
        print(f"{i}. {claim}")


if __name__ == "__main__":
    main()