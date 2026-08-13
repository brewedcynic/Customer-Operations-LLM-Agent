from langgraph.graph import StateGraph, END
from app.agent.state import AgentState
from app.agent.nodes import (
    sentiment_analysis_node,
    agent_node,
    tool_execution_node,
    escalation_node,
    should_continue
)

def create_workflow():
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("sentiment_analysis", sentiment_analysis_node)
    workflow.add_node("agent", agent_node)
    workflow.add_node("tools", tool_execution_node)
    workflow.add_node("escalate", escalation_node)

    # Define entry point
    workflow.set_entry_point("sentiment_analysis")

    # Edges
    workflow.add_edge("sentiment_analysis", "agent")

    # Conditional routing from agent
    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",
            "escalate": "escalate",
            "end": END
        }
    )

    # After tools execute, return to agent for final response synthesis
    workflow.add_edge("tools", "agent")
    workflow.add_edge("escalate", END)

    return workflow.compile()

# Compiled graph instance
agent_graph = create_workflow()
