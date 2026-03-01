from typing import TypedDict, List, Optional

class AgentState(TypedDict):
    """
    Represents the state of the code generation agent.
    """
    user_request: str
    intent: Optional[dict]
    relevant_rules: List[str]
    generated_code: Optional[dict]  # Keys: php, html, css, js, sql
    validation_feedback: Optional[str]
    iteration_count: int
    compliance_passed: bool
