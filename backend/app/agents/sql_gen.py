import json
import re
from app.llm_connector import generate_response
from app.database import get_schema_info

SYSTEM_INSTRUCTION = """
You are the SQL Generation Agent for an enterprise SQLite database.
Your task is to convert a user's natural language query into a single, valid, optimized SQLite SELECT query.

Rules:
1. ONLY generate SELECT queries. DO NOT generate INSERT, UPDATE, DELETE, DROP, ALTER, REPLACE, or CREATE statements.
2. Use ONLY the tables and columns defined in the schema.
3. Keep queries read-only and optimized.
4. When dealing with dates, use SQLite-compatible date functions (e.g. strftime('%Y-%m', sale_date) or date(sale_date)).
5. Always order results appropriately (e.g. order trends chronologically, order totals in descending order).
6. Limit results to a maximum of 100 rows unless specified otherwise, to avoid overloading the frontend.

You must return a JSON response with the following keys:
- "sql": The exact SQLite query string (single line or formatted, without any markdown backticks).
- "explanation": A brief explanation of the SQL structure and why those columns/tables were chosen.

Do not return any other text outside of the valid JSON object.
"""

def generate_sql(question: str, detected_intent: str) -> dict:
    """
    Generates a read-only SQLite query from the user's question.
    """
    schema_text, _ = get_schema_info()
    
    prompt = f"""
    Database Schema:
    {schema_text}
    
    Detected User Intent: {detected_intent}
    User Query: "{question}"
    
    Generate the appropriate SQLite query.
    """
    
    response_text = generate_response(
        prompt=prompt,
        system_instruction=SYSTEM_INSTRUCTION,
        json_mode=True
    )
    
    try:
        data = json.loads(response_text)
        sql = data.get("sql", "").strip()
        
        # Clean up any accidental markdown formatting (like ```sql ... ```)
        sql = re.sub(r"^```sql\s*", "", sql, flags=re.IGNORECASE)
        sql = re.sub(r"```$", "", sql).strip()
        data["sql"] = sql
        
        # Simple security guardrail
        is_safe, error_msg = validate_query_safety(sql)
        if not is_safe:
            data["sql"] = ""
            data["validation_error"] = error_msg
        else:
            data["validation_error"] = None
            
        return data
    except Exception as e:
        print(f"Error parsing SQL Generator Agent JSON: {e}. Raw response: {response_text}")
        return {
            "sql": "",
            "explanation": "Failed to generate SQL due to an internal error.",
            "validation_error": "JSON parsing failure in SQL generator."
        }

def validate_query_safety(sql: str) -> tuple[bool, str | None]:
    """
    Performs basic regex-based verification on the generated SQL 
    to prevent SQL injection or destructive operations.
    """
    if not sql:
        return False, "Query is empty."
        
    sql_clean = sql.strip().upper()
    
    # 1. Must start with SELECT or WITH
    if not (sql_clean.startswith("SELECT") or sql_clean.startswith("WITH")):
        return False, "Security Violation: Query must be a SELECT or CTE statement."
        
    # 2. Block forbidden terms
    forbidden_terms = ["INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE", "REPLACE", "TRUNCATE", "GRANT", "REVOKE"]
    for term in forbidden_terms:
        # Match word boundaries to avoid false positives (e.g. "campaign_id" containing "id")
        pattern = r"\b" + re.escape(term) + r"\b"
        if re.search(pattern, sql_clean):
            return False, f"Security Violation: Forbidden keyword '{term}' detected."
            
    return True, None
