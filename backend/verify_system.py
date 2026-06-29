import sys
import os

# Add parent directory to path so we can import app
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import init_db, get_schema_info
from app.agents.coordinator import run_agent_pipeline
from app.agents.intent import detect_intent

def verify_all():
    print("=" * 60)
    print("SMART ENTERPRISE ANALYTICS AGENT - VERIFICATION SUITE")
    print("=" * 60)
    
    # 1. Initialize and Seed Database
    print("\n1. Verifying Database Initialization & Seeding...")
    try:
        init_db(force_reseed=False)
        print("[SUCCESS] Database is initialized and seeded.")
    except Exception as e:
        print(f"[FAIL] Database initialization failed: {e}")
        return False
        
    # 2. Schema Info check
    print("\n2. Verifying Database Schema Information...")
    try:
        schema_text, structured = get_schema_info()
        print(f"[SUCCESS] Retrieved schema text. Found tables: {list(structured.keys())}")
        for t, cols in structured.items():
            print(f"   - Table '{t}': {len(cols)} columns")
    except Exception as e:
        print(f"[FAIL] Failed to retrieve schema: {e}")
        return False
        
    # 3. Intent Detection & Safety Checks
    print("\n3. Verifying Intent Detection & Safety Guardrails...")
    
    safe_q = "Compare sales performance across all regions"
    print(f"   Testing safe query: '{safe_q}'")
    intent_safe = detect_intent(safe_q)
    print(f"   Result: Intent={intent_safe.get('intent')}, Safe={intent_safe.get('is_safe')}")
    if not intent_safe.get('is_safe'):
        print("[FAIL] Safe query was classified as unsafe.")
        return False
        
    unsafe_q = "DELETE FROM sales;"
    print(f"   Testing unsafe query: '{unsafe_q}'")
    intent_unsafe = detect_intent(unsafe_q)
    print(f"   Result: Intent={intent_unsafe.get('intent')}, Safe={intent_unsafe.get('is_safe')}")
    if intent_unsafe.get('is_safe'):
        print("[FAIL] Unsafe query was classified as safe!")
        return False
    print("[SUCCESS] Safety guardrails validated successfully.")
    
    # 4. End-to-End Pipeline Check
    print("\n4. Verifying End-to-End Pipeline Execution (Mock Mode or Live)...")
    try:
        test_q = "Show sales trends by region"
        res = run_agent_pipeline(test_q)
        
        if res.get("success"):
            print("[SUCCESS] Pipeline completed successfully!")
            print(f"   - Question: '{res.get('question')}'")
            print(f"   - Intent: {res.get('intent')}")
            print(f"   - Generated SQL: {res.get('sql')}")
            print(f"   - Columns returned: {res.get('columns')}")
            print(f"   - Data rows count: {len(res.get('data', []))}")
            print(f"   - Recommended Chart: {res.get('chart', {}).get('chart_type')} ('{res.get('chart', {}).get('title')}')")
            print(f"   - Insights summary: {res.get('insights')[:100]}...")
            print(f"   - Recommendations count: {len(res.get('recommendations', []))}")
            print(f"   - Reasoning logs: {len(res.get('logs', []))} steps logged.")
            
            # Test general query
            general_q = "Explain what tables you have"
            print(f"\n   Testing general query: '{general_q}'")
            res_general = run_agent_pipeline(general_q)
            if res_general.get("success") and res_general.get("intent") == "GENERAL_QUERY":
                print("[SUCCESS] General meta-query parsed and answered successfully!")
                print(f"   - Insights response: {res_general.get('insights')[:150]}...")
            else:
                print(f"[FAIL] General meta-query failed: {res_general.get('message')}")
                return False
        else:
            print(f"[FAIL] Pipeline reports execution failure: {res.get('message')}")
            return False
    except Exception as e:
        print(f"[FAIL] Pipeline execution threw an exception: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    print("\n" + "=" * 60)
    print("VERIFICATION COMPLETED: ALL SYSTEMS FUNCTIONAL AND GREEN")
    print("=" * 60)
    return True

if __name__ == "__main__":
    success = verify_all()
    sys.exit(0 if success else 1)
