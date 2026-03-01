from langgraph.graph import StateGraph, END
from core_agent.state import AgentState
from core_agent.graph_nodes import analyze_intent, retrieve_context, generate_code, validate_compliance, execute_db_schema

def define_workflow():
    workflow = StateGraph(AgentState)

    # Define nodes
    workflow.add_node("analyze_intent", analyze_intent)
    workflow.add_node("retrieve_context", retrieve_context)
    workflow.add_node("generate_code", generate_code)
    workflow.add_node("validate_compliance", validate_compliance)
    workflow.add_node("execute_db", execute_db_schema)

    # Define edges
    workflow.set_entry_point("analyze_intent")
    workflow.add_edge("analyze_intent", "retrieve_context")
    workflow.add_edge("retrieve_context", "generate_code")
    workflow.add_edge("generate_code", "validate_compliance")

    # Conditional routing: if not passed, retry up to 3 times
    def should_continue(state: AgentState):
        if state["compliance_passed"]:
            return "execute_db"
        if state["iteration_count"] >= 3:
            return "execute_db"  # Give up and proceed with what we have
        return "generate_code"

    workflow.add_conditional_edges(
        "validate_compliance",
        should_continue,
        {
            "execute_db": "execute_db",
            "generate_code": "generate_code"
        }
    )
    workflow.add_edge("execute_db", END)

    return workflow.compile()

# Single app instance
app = define_workflow()
