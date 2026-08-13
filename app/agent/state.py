from typing import TypedDict, Annotated, Sequence, List, Dict, Any
from langchain_core.messages import BaseMessage
import operator

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]
    customer_sentiment: str  # "positive", "neutral", "frustrated", "angry"
    escalation_required: bool
    requires_human: bool
    context_data: Dict[str, Any]
