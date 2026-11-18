from langchain_core.messages import AIMessage, ToolMessage

from app.database.session import SessionLocal
from app.agent.graph import build_graph


def print_separator():
    print("=" * 80)


def run_agent(user_query: str):

    db = SessionLocal()

    try:

        print_separator()
        print("INVENTORY COPILOT")
        print_separator()

        print()
        print("User:")
        print(user_query)
        print()

        # Build graph using current DB session
        graph = build_graph(db)

        print("Graph built successfully.")
        print("Invoking graph...")
        print()

        initial_state = {
            "user_query": user_query,
            "messages": [],
        }

        result = graph.invoke(initial_state)

        print_separator()
        print("GRAPH EXECUTION COMPLETED")
        print_separator()

        messages = result.get("messages", [])

        print()
        print("MESSAGE COUNT:", len(messages))
        print()

        tools_used = []

        for message in messages:

            if isinstance(message, AIMessage):

                if message.tool_calls:

                    print("AI TOOL CALL:")

                    for tool_call in message.tool_calls:

                        tool_name = tool_call.get("name")

                        tools_used.append(tool_name)

                        print(
                            f"  Tool: {tool_name}"
                        )

                        print(
                            f"  Args: {tool_call.get('args', {})}"
                        )

                    print()

                elif message.content:

                    print("AI RESPONSE:")
                    print(message.content)
                    print()

            elif isinstance(message, ToolMessage):

                print("TOOL RESULT:")
                print(
                    f"  Tool: {message.name}"
                )
                print(
                    f"  Result: {message.content}"
                )
                print()

        print_separator()
        print("FINAL ANSWER")
        print_separator()

        final_answer = result.get("final_answer")

        if final_answer:
            print(final_answer)
        else:

            # Fallback: find last AI response
            final_answer = None

            for message in reversed(messages):

                if (
                    isinstance(message, AIMessage)
                    and message.content
                    and not message.tool_calls
                ):
                    final_answer = message.content
                    break

            if final_answer:
                print(final_answer)
            else:
                print("No final answer was produced.")

        print()
        print_separator()
        print("TOOLS USED")
        print_separator()

        if tools_used:

            for tool in dict.fromkeys(tools_used):
                print(f"• {tool}")

        else:
            print("No tools used.")

        print()

        return result

    except Exception as exc:

        print()
        print_separator()
        print("AGENT ERROR")
        print_separator()

        print(
            f"{type(exc).__name__}: {exc}"
        )

        raise

    finally:

        db.close()


if __name__ == "__main__":

    print()
    print("Starting test_agent_llm.py...")
    print()

    run_agent(
        "Show me the current inventory."
    )