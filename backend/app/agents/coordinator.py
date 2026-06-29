import time
import pandas as pd
import sqlite3
from app.agents.intent import detect_intent
from app.agents.sql_gen import generate_sql
from app.agents.visualizer import select_visualization
from app.agents.analyst import generate_insights
from app.database import get_db_connection
from app.llm_connector import generate_response

def run_agent_pipeline(question: str) -> dict:
    """
    Orchestrates the multi-agent system to process a natural language query,
    executes the generated SQLite query, generates charts, and analytical insights.
    Includes a self-healing loop for SQL errors.
    """
    logs = []
    start_time = time.time()
    
    def log_step(agent_name: str, message: str, data: dict = None):
        logs.append({
            "timestamp": time.strftime("%H:%M:%S"),
            "agent": agent_name,
            "message": message,
            "data": data
        })
        print(f"[{agent_name}] {message}")

    # Step 1: Intent Detection & Guardrails
    log_step("System", "Initiating query analysis pipeline...")
    
    intent_start = time.time()
    intent_res = detect_intent(question)
    intent = intent_res.get("intent", "UNKNOWN")
    is_safe = intent_res.get("is_safe", True)
    explanation = intent_res.get("explanation", "")
    
    log_step(
        "Intent Agent", 
        f"Detected intent: {intent}. Safe: {is_safe}.", 
        {"intent": intent, "is_safe": is_safe, "explanation": explanation, "latency_ms": int((time.time() - intent_start) * 1000)}
    )
    
    if not is_safe:
        log_step("System", "Pipeline blocked due to safety violations.")
        return {
            "success": False,
            "question": question,
            "error_type": "security_guardrail",
            "message": f"Query blocked: {explanation}",
            "logs": logs,
            "elapsed_seconds": round(time.time() - start_time, 2)
        }
    if intent == "GENERAL_QUERY":
        log_step("System", "Query classified as GENERAL_QUERY. Bypassing database execution engine.")
        
        # Step 5: Analyst Insights Agent
        analyst_start = time.time()
        insights_res = generate_insights(question, pd.DataFrame(), is_general=True)
        insights = insights_res.get("insights", "No insights generated.")
        recommendations = insights_res.get("recommendations", [])
        
        log_step(
            "Analyst Agent", 
            "Generated response for general capability query.", 
            {"insights": insights, "recommendations": recommendations, "latency_ms": int((time.time() - analyst_start) * 1000)}
        )
        
        log_step("System", "Analytics query pipeline completed successfully.")
        
        return {
            "success": True,
            "question": question,
            "intent": intent,
            "sql": None,
            "columns": [],
            "data": [],
            "chart": {
                "chart_type": "table",
                "x_column": "",
                "y_column": "",
                "title": "General Query Response",
                "explanation": "No chart layout chosen for general metadata query."
            },
            "insights": insights,
            "recommendations": recommendations,
            "logs": logs,
            "elapsed_seconds": round(time.time() - start_time, 2)
        }
    # Step 2: SQL Generation & Verification
    sql_start = time.time()
    sql_res = generate_sql(question, intent)
    sql = sql_res.get("sql", "").strip()
    sql_explanation = sql_res.get("explanation", "")
    validation_error = sql_res.get("validation_error")
    
    log_step(
        "SQL Generator Agent", 
        "Generated SQLite query.", 
        {"sql": sql, "explanation": sql_explanation, "validation_error": validation_error, "latency_ms": int((time.time() - sql_start) * 1000)}
    )
    
    if validation_error or not sql:
        return {
            "success": False,
            "question": question,
            "error_type": "validation_guardrail",
            "message": f"SQL validation failed: {validation_error}",
            "logs": logs,
            "elapsed_seconds": round(time.time() - start_time, 2)
        }

    # Step 3: SQL Execution & Self-Healing Loop
    conn = get_db_connection()
    df = pd.DataFrame()
    sql_exec_error = None
    
    log_step("Database Engine", "Executing generated SQL against database...")
    try:
        df = pd.read_sql_query(sql, conn)
        log_step("Database Engine", f"SQL executed successfully. Returned {len(df)} rows.")
    except Exception as e:
        sql_exec_error = str(e)
        log_step("Database Engine", f"Error executing SQL: {sql_exec_error}. Initiating self-healing loop...")
        
        # Self-healing attempt
        healed_sql_res = attempt_self_healing(question, sql, sql_exec_error)
        healed_sql = healed_sql_res.get("sql", "").strip()
        healed_explanation = healed_sql_res.get("explanation", "")
        
        log_step(
            "SQL Generator Agent (Self-Healing)", 
            "Regenerated repaired query.", 
            {"original_sql": sql, "repaired_sql": healed_sql, "explanation": healed_explanation}
        )
        
        try:
            df = pd.read_sql_query(healed_sql, conn)
            sql = healed_sql  # update the sql with the healed version
            sql_exec_error = None
            log_step("Database Engine", f"Repaired SQL executed successfully. Returned {len(df)} rows.")
        except Exception as retry_e:
            sql_exec_error = str(retry_e)
            log_step("Database Engine", f"Self-healing failed. Retry error: {sql_exec_error}")
            
    conn.close()
    
    if sql_exec_error:
        return {
            "success": False,
            "question": question,
            "error_type": "database_error",
            "message": f"Database execution error: {sql_exec_error}",
            "sql": sql,
            "logs": logs,
            "elapsed_seconds": round(time.time() - start_time, 2)
        }

    # Step 4: Visualizer Selection Agent
    viz_start = time.time()
    query_columns = list(df.columns)
    # Convert DataFrame to a list of dicts for parsing in JSON output
    data_list = df.to_dict(orient="records")
    
    viz_res = select_visualization(question, query_columns, data_list)
    chart_config = {
        "chart_type": viz_res.get("chart_type", "table"),
        "x_column": viz_res.get("x_column", ""),
        "y_column": viz_res.get("y_column", ""),
        "title": viz_res.get("title", "Query Visualization"),
        "explanation": viz_res.get("explanation", "")
    }
    
    log_step(
        "Visualizer Agent", 
        f"Selected chart type: {chart_config['chart_type']} using columns {chart_config['x_column']} vs {chart_config['y_column']}.", 
        {"config": chart_config, "latency_ms": int((time.time() - viz_start) * 1000)}
    )

    # Step 5: Analyst Insights Agent
    analyst_start = time.time()
    insights_res = generate_insights(question, df)
    insights = insights_res.get("insights", "No insights generated.")
    recommendations = insights_res.get("recommendations", [])
    
    log_step(
        "Analyst Agent", 
        "Generated business insights and recommendations.", 
        {"insights": insights, "recommendations": recommendations, "latency_ms": int((time.time() - analyst_start) * 1000)}
    )

    log_step("System", "Analytics query pipeline completed successfully.")
    
    return {
        "success": True,
        "question": question,
        "intent": intent,
        "sql": sql,
        "columns": query_columns,
        "data": data_list,
        "chart": chart_config,
        "insights": insights,
        "recommendations": recommendations,
        "logs": logs,
        "elapsed_seconds": round(time.time() - start_time, 2)
    }

def attempt_self_healing(question: str, failing_sql: str, error_message: str) -> dict:
    """
    Sends the original question, failing SQL, and SQLite error message
    back to the LLM to get a repaired version of the SQL query.
    """
    from app.database import get_schema_info
    schema_text, _ = get_schema_info()
    
    SYSTEM_INSTRUCTION = """
    You are the SQL Healing Agent.
    A generated SQLite SELECT query failed to execute due to a syntax or operational error.
    Your job is to fix the query so that it runs successfully on SQLite.
    
    Analyze the schema, the failing query, and the error message. Output a repaired SQLite SELECT query.
    
    You must return a JSON response with the following keys:
    - "sql": The corrected SQLite query string (single line or formatted, no backticks).
    - "explanation": Brief explanation of the fix.
    """
    
    prompt = f"""
    Database Schema:
    {schema_text}
    
    User Question: "{question}"
    Failing SQL:
    `{failing_sql}`
    
    SQLite Error Message:
    "{error_message}"
    
    Please correct the SQL query to resolve the error.
    """
    
    response_text = generate_response(
        prompt=prompt,
        system_instruction=SYSTEM_INSTRUCTION,
        json_mode=True
    )
    
    try:
        return json.loads(response_text)
    except Exception as e:
        print(f"Self-healing parsing failed: {e}")
        return {
            "sql": failing_sql,
            "explanation": "Failed to parse self-healing response."
        }
