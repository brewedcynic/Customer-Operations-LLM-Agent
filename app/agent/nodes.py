import os
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage
from langchain_openai import ChatOpenAI
from app.agent.state import AgentState
from app.agent.tools import tools, tools_dict

# Initialize LLM
model_name = os.getenv("OPENAI_MODEL", "gpt-4o")
llm = ChatOpenAI(model=model_name, temperature=0.2)
llm_with_tools = llm.bind_tools(tools)

SYSTEM_PROMPT = """You are an expert, empathetic, and efficient Autonomous Customer Operations Agent for an e-commerce platform.
Your goal is to assist customers with order lookups, account inquiries, and refund workflows.

Guidelines:
1. Always be polite, professional, and concise.
2. When a customer asks about an order or refund, use the appropriate tools (`get_order_details`, `get_account_info`, `initiate_refund`) to fetch real-time data from the database.
3. If a customer is extremely angry, frustrated, or demanding a manager, acknowledge their frustration and trigger the escalation workflow.
4. Never make up order details or refund amounts. Always fetch real data via tools.
5. For refund requests, verify the order details first before initiating a refund.
"""

def sentiment_analysis_node(state: AgentState) -> AgentState:
    """Analyze the sentiment of the latest user message."""
    messages = state["messages"]
    if not messages:
        return {"customer_sentiment": "neutral", "escalation_required": False}
    
    latest_message = messages[-1]
    if not isinstance(latest_message, HumanMessage):
        return {}

    content = latest_message.content.lower()
    
    # Simple deterministic + heuristic sentiment evaluation
    angry_keywords = ["sucks", "terrible", "worst", "unacceptable", "lawyer", "fraud", "scam", "angry", "furious", "manager", "idiot"]
    frustrated_keywords = ["delay", "waiting", "slow", "still haven't", "disappointed", "where is"]

    if any(word in content for word in angry_keywords):
        sentiment = "angry"
        escalate = True
    elif any(word in content for word in frustrated_keywords):
        sentiment = "frustrated"
        escalate = False
    else:
        sentiment = "neutral"
        escalate = False

    return {
        "customer_sentiment": sentiment,
        "escalation_required": escalate
    }

def agent_node(state: AgentState) -> AgentState:
    """Core LLM agent node that decides whether to respond directly or call a tool."""
    messages = state["messages"]
    
    # Prepend system prompt if not present
    if not isinstance(messages[0], SystemMessage):
        full_messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(messages)
    else:
        full_messages = list(messages)

    response = llm_with_tools.invoke(full_messages)
    return {"messages": [response]}

def tool_execution_node(state: AgentState) -> AgentState:
    """Execute tool calls requested by the LLM agent."""
    messages = state["messages"]
    last_message = messages[-1]
    
    if not hasattr(last_message, "tool_calls") or not last_message.tool_calls:
        return {}

    tool_messages = []
    for tool_call in last_message.tool_calls:
        tool_name = tool_call["name"]
        tool_args = tool_call["args"]
        tool_to_call = tools_dict.get(tool_name)

        if not tool_to_call:
            result = f"Error: Tool {tool_name} not found."
        else:
            try:
                result = tool_to_call.invoke(tool_args)
            except Exception as e:
                result = f"Error executing tool {tool_name}: {str(e)}"

        tool_messages.append(
            ToolMessage(
                content=str(result),
                tool_call_id=tool_call["id"]
            )
        )

    return {"messages": tool_messages}

def escalation_node(state: AgentState) -> AgentState:
    """Node executed when edge cases or angry customers require human supervisor intervention."""
    escalation_message = AIMessage(
        content="I understand your frustration, and I want to make this right. I am escalating your case directly to a senior customer support supervisor who will review your situation and contact you shortly."
    )
    return {
        "messages": [escalation_message],
        "requires_human": True
    }

def should_continue(state: AgentState) -> str:
    """Conditional routing after sentiment analysis or agent response."""
    # Check if escalation is explicitly triggered
    if state.get("escalation_required", False):
        return "escalate"

    messages = state["messages"]
    last_message = messages[-1]

    # If the LLM made tool calls, route to tools
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"

    return "end"
