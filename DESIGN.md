# GenCode AI: ERP-Standardized Full-Stack Code Generation Agent

## 1. Overview
GenCode AI is an advanced, AI-driven developer tool designed to accelerate the full-stack development process while strictly adhering to company-specific ERP standards. It uses a combination of **Django**, **LangChain**, and **LangGraph** to create a stateful, autonomous coding agent.

### Agent Type
**ERP-Standardized Full-Stack Code Generation Agent**

---

## 2. System Architecture

### Components:
1.  **Django API Layer**: Orchestrates requests, manages user sessions, and provides the interface for developers.
2.  **LangGraph Workflow**: A stateful graph that manages the sequence of operations:
    *   **Intent Analysis**: Parses natural language to determine form requirements and functionality.
    *   **Context Retrieval (RAG)**: Retrieves relevant ERP coding patterns and "Common Rules" from a Vector Database.
    *   **Code Generation Node**: Generates production-ready, interlinked PHP, HTML, CSS, JS, and SQL code.
    *   **Compliance Validator**: A self-correction loop that ensures the generated code matches the company's `.md` standards.
3.  **Knowledge Base (Vector DB)**: Stores the company's "Common Rules" and existing ERP website code for context-aware generation.
4.  **Database Tool**: A secure interface to dynamically execute MySQL schema changes.

---

## 3. Implementation Workflow

### Step 1: Ingesting Company Knowledge (Feeding the Agent)
To make the agent understand your company's ERP standards, we use a **Retrieval-Augmented Generation (RAG)** approach.
*   **Guideline for Feeding Code**:
    1.  Collect your common working patterns into a `rules.md` file.
    2.  Gather snippets of your best ERP code (PHP controllers, HTML layouts, SQL schemas).
    3.  Use the `ingestion.py` script to chunk, embed, and store this data in **ChromaDB**.
    4.  Whenever a request is made, the agent "looks up" these patterns before writing a single line of code.

### Step 2: Intent Understanding
The agent uses an LLM to decompose the user's prompt (e.g., "I need a student registration form") into a structured JSON object containing:
*   Required fields (name, email, age).
*   Database table requirements.
*   Validation rules.

### Step 3: Dynamic Generation with Interlinking
Code is not generated in isolation. The agent ensures:
*   The **SQL** matches the **PHP** models.
*   The **HTML** form `name` attributes match the **PHP** `$_POST` keys.
*   **CSS** classes follow the company's UI kit.
*   **JS** validation is consistent with backend logic.

### Step 4: Strict Compliance Validation
The agent compares the generated code against the retrieved rules. If the company rule says "Always use PDO for database queries" and the agent used `mysqli`, the validator will flag it and trigger a regeneration cycle.

---

## 4. Integration into Project Architecture

The integration happens within the `core_agent` Django app:
*   `views.py`: Endpoint for user requests.
*   `graph.py`: Defines the LangGraph workflow.
*   `ingestion.py`: Handles rules/code feeding.
*   `prompts.py`: Contains specialized system prompts enforcing ERP standards.
