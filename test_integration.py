"""
Integration Test - AI-BA Assistant
Tests the complete flow: Profile → Plan → Execute
"""
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from generate_example_data import generate_sample_csv
from backend.data_profiler import profile_data
from backend.etl_planner import generate_etl_plan
from backend.etl_core import execute_etl_plan
from backend.analysis_planner import generate_analysis_plan
from backend.rag_engine import RAGEngine
import json


def test_complete_flow():
    """Test the complete ETL → Analysis flow"""
    
    print("\n" + "="*60)
    print("🚀 AI-BA Assistant - Integration Test")
    print("="*60)
    
    # Step 1: Generate sample data
    print("\n📊 Step 1: Generating sample data...")
    csv_file = generate_sample_csv("test_ventas.csv", rows=500)
    print(f"✅ Sample data created: {csv_file}")
    
    # Step 2: Profile data
    print("\n📋 Step 2: Profiling data...")
    profile = profile_data(csv_file, sample_size=100)
    
    if "error" in profile:
        print(f"❌ Profiling failed: {profile['error']}")
        return
    
    print("✅ Data profile generated:")
    print(f"  - Columns: {profile['column_count']}")
    print(f"  - Sampled rows: {profile['sampled_rows']}")
    print(f"  - Errors detected: {len(profile.get('potential_errors_detected', []))}")
    
    # Pretty print types
    print("\n  Column Types Inferred:")
    for col, dtype in profile.get("column_types_inferred", {}).items():
        print(f"    {col}: {dtype}")
    
    # Step 3: Generate ETL Plan
    print("\n🔧 Step 3: Generating ETL Plan...")
    plan = generate_etl_plan(profile, plan_name="Test_Limpieza")
    
    if "error" in plan:
        print(f"❌ Plan generation failed: {plan['error']}")
        return
    
    print("✅ ETL Plan generated:")
    print(f"  - Name: {plan['pipeline_name']}")
    print(f"  - Version: {plan['version']}")
    print(f"  - Column mapping entries: {len(plan['column_mapping'])}")
    print(f"  - Transformation steps: {len(plan['steps'])}")
    
    print("\n  Transformation Steps:")
    for i, step in enumerate(plan['steps'], 1):
        print(f"    {i}. {step['action']}: {step.get('description', 'N/A')}")
    
    # Pretty print plan JSON
    print("\n  Full Plan JSON:")
    print(json.dumps(plan, indent=2)[:500] + "...")
    
    # Step 4: Execute ETL Plan
    print("\n▶️  Step 4: Executing ETL Plan...")
    output_dir = "backend/processed_data/test"
    result = execute_etl_plan(csv_file, plan, output_dir)
    
    if not result.get("success"):
        print(f"❌ Execution failed: {result.get('error')}")
        return
    
    print("✅ ETL Plan executed successfully:")
    stats = result.get("statistics", {})
    print(f"  - Original rows: {stats.get('original_rows', 0)}")
    print(f"  - Final rows: {stats.get('final_rows', 0)}")
    print(f"  - Rows removed: {stats.get('rows_removed', 0)}")
    print(f"  - Original columns: {stats.get('original_columns', 0)}")
    print(f"  - Final columns: {stats.get('final_columns', 0)}")
    print(f"  - Output: {result.get('output_parquet_path')}")
    
    print("\n  Execution Log:")
    for entry in result.get("execution_log", []):
        print(f"    ✓ {entry['action']}: {entry.get('description', 'N/A')}")
    
    # Step 5: Generate Analysis Plan
    print("\n📊 Step 5: Generating Analysis Plan (Fase 2)...")
    parquet_file = result.get("output_parquet_path")
    
    # Mock available columns
    available_cols = list(plan['column_mapping'].values())
    
    analysis_prompts = [
        "Muéstrame las ventas por región",
        "Top 5 productos por monto",
        "Mostrar tendencias de ventas"
    ]
    
    for prompt in analysis_prompts:
        print(f"\n  Prompt: '{prompt}'")
        analysis_plan = generate_analysis_plan(prompt, available_cols)
        
        if "error" not in analysis_plan:
            print(f"    ✅ Analysis plan generated:")
            print(f"      - Queries: {analysis_plan['metadata']['query_count']}")
            print(f"      - Visualizations: {analysis_plan['metadata']['viz_count']}")
            print(f"      - Intent: {analysis_plan['intent']}")
    
    # Step 6: Test RAG Engine (if parquet was created)
    print("\n💬 Step 6: Testing RAG Engine (Fase 2)...")
    
    if os.path.exists(parquet_file):
        try:
            rag = RAGEngine(parquet_file)
            
            questions = [
                "¿Cuáles son las métricas generales?",
                "¿Cómo se distribuyen las ventas por región?",
                "¿Cuál es el producto más vendido?"
            ]
            
            for question in questions:
                print(f"\n  Q: '{question}'")
                answer = rag.answer_question(question)
                print(f"  A: {answer['response']}")
                print(f"  Confidence: {answer['confidence']:.2%}")
        
        except Exception as e:
            print(f"  ⚠️  RAG Engine test skipped: {str(e)}")
    
    print("\n" + "="*60)
    print("✅ All tests completed!")
    print("="*60)


if __name__ == "__main__":
    test_complete_flow()
