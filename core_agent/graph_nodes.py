import json
import os
from openai import OpenAI
from core_agent.state import AgentState
from core_agent.ingestion import get_relevant_rules

# Lazy initialization of OpenAI client to facilitate testing
_client = None

def get_client():
    global _client
    if _client is None:
        _client = OpenAI()
    return _client

def analyze_intent(state: AgentState) -> AgentState:
    """
    Analyzes user intent to determine required form fields, database requirements, and functionality.
    """
    prompt = f"""
    Analyze the following user request for a code generation task:
    "{state['user_request']}"

    Return a JSON object with:
    1. "functionality": Brief description of what the user wants.
    2. "form_fields": List of fields needed (label, name, type).
    3. "db_table": Suggested table name and main columns.
    4. "language_requirements": List of languages needed (PHP, HTML, CSS, JS, SQL).

    Response format must be ONLY the JSON object.
    """

    client = get_client()
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"}
    )

    intent = json.loads(response.choices[0].message.content)
    state['intent'] = intent
    state['iteration_count'] = state.get('iteration_count', 0) + 1

    print(f"--- Node: analyze_intent completed ---")
    return state

def retrieve_context(state: AgentState) -> AgentState:
    """
    Retrieves relevant ERP coding standards based on the analyzed intent.
    """
    query = f"{state['intent']['functionality']} {state['intent'].get('db_table', '')}"
    rules = get_relevant_rules(query)
    state['relevant_rules'] = rules

    print(f"--- Node: retrieve_context completed ---")
    return state

def generate_code(state: AgentState) -> AgentState:
    """
    Generates interlinked PHP, HTML, CSS, JS, and SQL code based on intent and rules.
    """
    intent = state['intent']
    rules = "\n".join(state['relevant_rules'])

    prompt = f"""
    You are an ERP-Standardized Full-Stack Code Generation Agent.

    User Requirements: {intent['functionality']}
    Form Fields: {json.dumps(intent['form_fields'])}
    Database Table: {intent.get('db_table', 'N/A')}

    STRICT COMPLIANCE RULES:
    {rules}

    Generate production-ready, interlinked code in a JSON object with keys: "php", "html", "css", "js", "sql".
    Ensure the codes are interlinked (e.g., HTML names match PHP POST keys, JS validates HTML inputs).
    """

    client = get_client()
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"}
    )

    state['generated_code'] = json.loads(response.choices[0].message.content)
    print(f"--- Node: generate_code completed ---")
    return state

def validate_compliance(state: AgentState) -> AgentState:
    """
    Validates the generated code against the ERP rules.
    """
    rules = "\n".join(state['relevant_rules'])
    code_json = json.dumps(state['generated_code'])

    prompt = f"""
    You are a Code Compliance Auditor.

    RULES:
    {rules}

    GENERATED CODE:
    {code_json}

    Verify if the code strictly follows the rules.
    Return a JSON object with:
    1. "passed": true/false
    2. "feedback": Detail any violations found, or "All good" if passed.
    """

    client = get_client()
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"}
    )

    result = json.loads(response.choices[0].message.content)
    state['compliance_passed'] = result['passed']
    state['validation_feedback'] = result['feedback']

    print(f"--- Node: validate_compliance completed. Passed: {result['passed']} ---")
    return state

import pymysql

def execute_db_schema(state: AgentState) -> AgentState:
    """
    Executes the SQL schema change if compliance is passed.
    """
    if state['compliance_passed'] and state['generated_code'].get('sql'):
        sql = state['generated_code']['sql']
        print(f"Executing SQL Schema Change:\n{sql}")

        # Database connection parameters from environment
        host = os.getenv("MYSQL_HOST", "localhost")
        user = os.getenv("MYSQL_USER", "root")
        password = os.getenv("MYSQL_PASSWORD", "")
        db = os.getenv("MYSQL_DB", "")

        if not db:
            print("Database name not provided. Skipping execution.")
            return state

        try:
            connection = pymysql.connect(
                host=host,
                user=user,
                password=password,
                database=db,
                cursorclass=pymysql.cursors.DictCursor
            )
            with connection.cursor() as cursor:
                # Multi-statement execution might be needed depending on the LLM output
                # For safety, we split by semicolon
                for statement in sql.split(';'):
                    if statement.strip():
                        cursor.execute(statement)
            connection.commit()
            connection.close()
            print("SQL execution successful.")
        except Exception as e:
            print(f"Error executing SQL: {e}")
            state['compliance_passed'] = False
            state['validation_feedback'] = f"Database execution error: {str(e)}"

    return state
