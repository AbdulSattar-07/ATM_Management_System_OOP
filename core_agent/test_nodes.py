import os
import json
from unittest.mock import MagicMock, patch
from core_agent.state import AgentState
from core_agent.graph_nodes import analyze_intent

from core_agent.graph_nodes import generate_code, retrieve_context, validate_compliance

def test_analyze_intent():
    # Mocking OpenAI client and response
    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.choices[0].message.content = json.dumps({
        "functionality": "Student Registration",
        "form_fields": [
            {"label": "Name", "name": "student_name", "type": "text"},
            {"label": "Email", "name": "student_email", "type": "email"}
        ],
        "db_table": "students",
        "language_requirements": ["PHP", "HTML", "CSS", "JS", "SQL"]
    })
    mock_client.chat.completions.create.return_value = mock_response

    with patch('core_agent.graph_nodes.get_client', return_value=mock_client):
        initial_state: AgentState = {
            "user_request": "I need a student registration form with name and email.",
            "intent": None,
            "relevant_rules": [],
            "generated_code": None,
            "validation_feedback": None,
            "iteration_count": 0,
            "compliance_passed": False
        }

        result = analyze_intent(initial_state)

        assert result['intent']['functionality'] == "Student Registration"
        assert len(result['intent']['form_fields']) == 2
        assert result['iteration_count'] == 1
        print("analyze_intent node test passed!")

def test_generate_code():
    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.choices[0].message.content = json.dumps({
        "php": "<?php // PHP code ?>",
        "html": "<form></form>",
        "css": "body { }",
        "js": "console.log('test');",
        "sql": "CREATE TABLE students (...);"
    })
    mock_client.chat.completions.create.return_value = mock_response

    with patch('core_agent.graph_nodes.get_client', return_value=mock_client):
        state: AgentState = {
            "user_request": "I need a student registration form.",
            "intent": {"functionality": "Student Registration", "form_fields": [], "db_table": "students"},
            "relevant_rules": ["Rule 1: Always use PDO"],
            "generated_code": None,
            "validation_feedback": None,
            "iteration_count": 0,
            "compliance_passed": False
        }

        result = generate_code(state)
        assert "php" in result['generated_code']
        assert "sql" in result['generated_code']
        print("generate_code node test passed!")

def test_validate_compliance():
    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.choices[0].message.content = json.dumps({
        "passed": True,
        "feedback": "All good"
    })
    mock_client.chat.completions.create.return_value = mock_response

    with patch('core_agent.graph_nodes.get_client', return_value=mock_client):
        state: AgentState = {
            "user_request": "...",
            "intent": {},
            "relevant_rules": ["Rule 1: Always use PDO"],
            "generated_code": {"php": "<?php PDO::connect(...); ?>"},
            "validation_feedback": None,
            "iteration_count": 0,
            "compliance_passed": False
        }

        result = validate_compliance(state)
        assert result['compliance_passed'] is True
        print("validate_compliance node test passed!")

if __name__ == "__main__":
    test_analyze_intent()
    test_generate_code()
    test_validate_compliance()
