import json
from app.llm_connector import generate_response

SYSTEM_INSTRUCTION = """
You are the Data Visualization Selector Agent.
Your job is to examine the query results (specifically the column names and data types) and recommend the most effective visualization chart type.

Chart Selection Rules:
1. LINE: Best for time-series data or trends over time (e.g. columns like 'sale_date', 'month', 'year' are present).
2. BAR: Best for comparing categories, regions, or products (e.g. columns like 'region', 'product_category', 'product_name' are present and there are multiple categories).
3. PIE: Best for displaying composition or percentage share of a small number of categories (<= 6 categories, e.g. customer segment share, region share).
4. SCATTER: Best for comparing two numerical columns to look for correlations (e.g. campaign spend vs revenue, quantity vs revenue).
5. TABLE: Choose this if the data is just a list of detailed records (like list of recent sales) and does not benefit from aggregation charting.

You must return a JSON response with the following keys:
- "chart_type": The recommended chart type (one of: "line", "bar", "pie", "scatter", "table").
- "x_column": The column name to plot on the X-axis (or labels for a pie chart). Must match one of the query columns.
- "y_column": The column name to plot on the Y-axis (or values for a pie chart). Must match one of the query columns.
- "title": A descriptive title for the chart based on the query.
- "explanation": A 1-sentence reasoning for choosing this chart type.

Do not return any other text outside of the valid JSON object.
"""

def select_visualization(question: str, query_columns: list, sample_data: list) -> dict:
    """
    Examines query columns and sample rows to select the optimal Plotly chart type.
    """
    if not query_columns:
        return {
            "chart_type": "table",
            "x_column": "",
            "y_column": "",
            "title": "Data Table",
            "explanation": "No data returned to visualize."
        }
        
    prompt = f"""
    User Question: "{question}"
    Query Columns: {query_columns}
    Sample Data (up to 3 rows): {sample_data[:3]}
    
    Select the best chart configuration.
    """
    
    response_text = generate_response(
        prompt=prompt,
        system_instruction=SYSTEM_INSTRUCTION,
        json_mode=True
    )
    
    try:
        data = json.loads(response_text)
        
        # Validation: check if x_column and y_column actually exist in the data columns
        x_col = data.get("x_column", "")
        y_col = data.get("y_column", "")
        
        # Case insensitive check and correction
        columns_lower = [col.lower() for col in query_columns]
        
        if x_col and x_col.lower() in columns_lower:
            idx = columns_lower.index(x_col.lower())
            data["x_column"] = query_columns[idx]
        else:
            data["x_column"] = query_columns[0] if len(query_columns) > 0 else ""
            
        if y_col and y_col.lower() in columns_lower:
            idx = columns_lower.index(y_col.lower())
            data["y_column"] = query_columns[idx]
        else:
            # Pick a numeric column for Y if possible
            data["y_column"] = query_columns[1] if len(query_columns) > 1 else (query_columns[0] if len(query_columns) > 0 else "")
            
        return data
    except Exception as e:
        print(f"Error parsing Visualizer Agent JSON: {e}. Raw response: {response_text}")
        return {
            "chart_type": "table",
            "x_column": query_columns[0] if len(query_columns) > 0 else "",
            "y_column": query_columns[1] if len(query_columns) > 1 else "",
            "title": "Query Results",
            "explanation": "Defaulted to table view due to visualization selector parser failure."
        }
