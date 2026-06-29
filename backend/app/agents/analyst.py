import json
import pandas as pd
from app.llm_connector import generate_response

SYSTEM_INSTRUCTION = """
You are the Senior Business Analyst Agent.
Your job is to examine the query results (provided as a summary and sample data) and write professional, concise analytical insights.

Rules:
1. Be concise: Provide a 2-3 sentence executive summary of the key findings.
2. Be specific: Reference actual numbers, percentages, dates, and names from the data (do not just say "sales increased", say "sales increased by 14.5% to $45,000").
3. Think about business implications: Explain the *why* or the *so what* behind the data.
4. Give actionable advice: Suggest 2 practical recommendations based on these findings.

You must return a JSON response with the following keys:
- "insights": A string containing the analytical summary (Markdown format supported).
- "recommendations": A list of strings, each containing a specific, actionable business recommendation.

Do not return any other text outside of the valid JSON object.
"""

SYSTEM_INSTRUCTION_GENERAL = """
You are the Senior Business Analyst Agent.
The user asked a general or meta-question about your capabilities, function, database schema, or queries you support.
Your job is to answer this question comprehensively, helpfully, and professionally in the context of business analytics.

Rules:
1. Explain your capabilities or list/explain the tables and columns in the schema if they asked about them.
2. Maintain a professional, executive tone.
3. Suggest 2-3 interesting queries they can try.

You must return a JSON response with the following keys:
- "insights": A string containing your answer to their question (Markdown format supported).
- "recommendations": A list of 2-3 specific queries they can click/try.

Do not return any other text outside of the valid JSON object.
"""

def generate_insights(question: str, df: pd.DataFrame, is_general: bool = False) -> dict:
    """
    Analyzes the query result dataframe and generates business insights.
    Also handles general meta-questions about the agent or schema.
    """
    if is_general:
        from app.database import get_schema_info
        schema_text, _ = get_schema_info()
        prompt = f"""
        User Question: "{question}"
        
        Database Schema:
        {schema_text}
        
        Respond to the user's question about the database schema, tables, columns, or capabilities.
        """
        response_text = generate_response(
            prompt=prompt,
            system_instruction=SYSTEM_INSTRUCTION_GENERAL,
            json_mode=True
        )
        try:
            return json.loads(response_text)
        except Exception as e:
            print(f"Error parsing Analyst Agent General JSON: {e}")
            return {
                "insights": "I am an enterprise analytics agent with access to sales, inventory, and marketing campaign tables.",
                "recommendations": ["Compare sales by region", "Show monthly sales trends in 2025"]
            }

    if df.empty:
        return {
            "insights": "No data available to analyze.",
            "recommendations": ["Ensure query parameters are correct.", "Check if date ranges contain valid data."]
        }
        
    # Generate a textual summary of the dataframe to pass as context
    num_rows = len(df)
    cols = list(df.columns)
    
    # Calculate basic stats for context
    summary_stats = ""
    # If there's a numeric column, get some stats
    numeric_cols = df.select_dtypes(include=['number']).columns
    for col in numeric_cols:
        summary_stats += f"- Column '{col}': Total = {df[col].sum():,.2f}, Average = {df[col].mean():,.2f}, Max = {df[col].max():,.2f}, Min = {df[col].min():,.2f}\n"
        
    # Convert data to a markdown string (limit rows to avoid token bloat)
    data_md = df.head(20).to_markdown(index=False)
    if num_rows > 20:
        data_md += f"\n\n*(Showing top 20 of {num_rows} total rows)*"
        
    prompt = f"""
    User Question: "{question}"
    
    Dataset Summary:
    - Number of rows: {num_rows}
    - Column names: {cols}
    {summary_stats}
    
    Query Data:
    {data_md}
    
    Analyze the data and return your insights.
    """
    
    response_text = generate_response(
        prompt=prompt,
        system_instruction=SYSTEM_INSTRUCTION,
        json_mode=True
    )
    
    try:
        return json.loads(response_text)
    except Exception as e:
        print(f"Error parsing Analyst Agent JSON: {e}. Raw response: {response_text}")
        return {
            "insights": f"Analyzed {num_rows} records. Key columns: {', '.join(cols)}.",
            "recommendations": ["Review the visual dashboard for breakdown trends."]
        }
