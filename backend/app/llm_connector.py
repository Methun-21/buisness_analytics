import os
import re
import json
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Load env variables from backend/.env
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))

# Retrieve API key
api_key = os.getenv("GEMINI_API_KEY")
client = None
gemini_available = False

if api_key:
    try:
        # Initialize the new Google GenAI client (modern google-genai SDK)
        client = genai.Client(api_key=api_key)
        gemini_available = True
        print("Gemini API Client configured successfully using google-genai SDK.")
    except Exception as e:
        print(f"Error configuring Gemini Client: {e}")
else:
    print("WARNING: GEMINI_API_KEY environment variable not found. Fallback to mock LLM will be active.")

def generate_response(prompt: str, system_instruction: str = None, json_mode: bool = False) -> str:
    """
    Sends a prompt to the Gemini API using the modern google-genai SDK (model: gemini-2.5-flash).
    If GEMINI_API_KEY is not set or the request fails, it falls back to a rule-based mock responder
    to ensure the application remains functional and testable out-of-the-box.
    """
    if gemini_available and client:
        try:
            # Configure generation parameters using Types
            config = types.GenerateContentConfig()
            
            if system_instruction:
                config.system_instruction = system_instruction
                
            if json_mode:
                config.response_mime_type = "application/json"
            
            # Use the latest model 'gemini-2.5-flash'
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=config
            )
            
            if response and response.text:
                return response.text.strip()
        except Exception as e:
            print(f"Gemini API request failed: {e}. Falling back to Mock responder.")
            # Fall through to mock responder
            
    return _generate_mock_response(prompt, system_instruction, json_mode)

def _generate_mock_response(prompt: str, system_instruction: str = None, json_mode: bool = False) -> str:
    """
    A rule-based mock LLM that parses the prompt for keywords and responds
    with realistic SQL, intents, chart selections, or insights.
    This guarantees that the agent works out of the box without api keys!
    """
    prompt_lower = prompt.lower()
    
    # 1. Mocking Intent Detection Agent
    if system_instruction and "intent" in system_instruction.lower():
        if any(w in prompt_lower for w in ["drop", "delete", "truncate", "update", "insert"]):
            intent = "INVALID_UNSAFE"
        elif any(w in prompt_lower for w in ["trend", "over time", "monthly", "daily", "timeline", "quarter"]):
            intent = "TREND_ANALYSIS"
        elif any(w in prompt_lower for w in ["compare", "vs", "versus", "comparison", "difference"]):
            intent = "COMPARISON"
        else:
            intent = "KPI_ANALYSIS"
            
        result = {
            "intent": intent,
            "explanation": f"Classified as {intent} based on query keywords.",
            "is_safe": intent != "INVALID_UNSAFE"
        }
        return json.dumps(result) if json_mode else str(result)
        
    # 2. Mocking SQL Generation Agent
    if system_instruction and "sql" in system_instruction.lower():
        if "sales" in prompt_lower:
            if "region" in prompt_lower:
                sql = "SELECT region, SUM(revenue) as total_revenue, SUM(quantity) as total_quantity FROM sales GROUP BY region ORDER BY total_revenue DESC;"
            elif "trend" in prompt_lower or "time" in prompt_lower or "q1" in prompt_lower or "quarter" in prompt_lower:
                sql = "SELECT strftime('%Y-%m', sale_date) as month, SUM(revenue) as total_revenue FROM sales GROUP BY month ORDER BY month;"
            elif "product" in prompt_lower or "category" in prompt_lower:
                sql = "SELECT product_category, SUM(revenue) as total_revenue FROM sales GROUP BY product_category ORDER BY total_revenue DESC;"
            elif "customer" in prompt_lower or "segment" in prompt_lower:
                sql = "SELECT customer_segment, SUM(revenue) as total_revenue FROM sales GROUP BY customer_segment ORDER BY total_revenue DESC;"
            else:
                sql = "SELECT sale_date, region, product_name, revenue FROM sales LIMIT 50;"
        elif "inventory" in prompt_lower or "stock" in prompt_lower:
            sql = "SELECT product_name, product_category, stock_level, warehouse_location FROM inventory WHERE stock_level < 150 ORDER BY stock_level ASC;"
        elif "campaign" in prompt_lower or "marketing" in prompt_lower:
            sql = "SELECT campaign_name, spend, region, leads_generated FROM marketing_campaigns ORDER BY leads_generated DESC;"
        else:
            sql = "SELECT region, SUM(revenue) as total_revenue FROM sales GROUP BY region;"
            
        result = {
            "sql": sql,
            "explanation": "Generated read-only SQL query by scanning table schemas and query context."
        }
        return json.dumps(result) if json_mode else str(result)
        
    # 3. Mocking Chart Selection Agent
    if system_instruction and "visual" in system_instruction.lower():
        chart_type = "bar"
        if "month" in prompt_lower or "date" in prompt_lower or "year" in prompt_lower:
            chart_type = "line"
        elif "segment" in prompt_lower or "category" in prompt_lower:
            chart_type = "pie"
            
        result = {
            "chart_type": chart_type,
            "x_column": "",  # Will be resolved by visualizer agent logic
            "y_column": "",
            "title": "Query Results Visualization"
        }
        return json.dumps(result) if json_mode else str(result)
        
    # 4. Mocking Insight Generation Agent
    if system_instruction and "insight" in system_instruction.lower() or "analyst" in system_instruction.lower():
        result = {
            "insights": "Sales performance shows steady growth with the North region leading in revenue contributions. High stock levels are maintained for top-selling items, though certain office supplies are approaching reorder thresholds.",
            "recommendations": ["Optimize inventory levels in Seattle-West warehouse.", "Allocate more marketing spend to underperforming regions."]
        }
        return json.dumps(result) if json_mode else str(result)
        
    if json_mode:
        return json.dumps({"response": "This is a generic mock response."})
    return "This is a generic mock response."
