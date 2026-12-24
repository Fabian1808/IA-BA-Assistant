"""
Analysis Planner - Fase 2
Converts natural language prompts into Polars query plans and Streamlit dashboard layouts
"""
import json
import re
from typing import Dict, List, Any, Optional


def generate_analysis_plan(
    prompt: str,
    available_columns: List[str],
    available_data: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Convert a natural language prompt into an analysis plan
    
    The LLM analyzes the prompt and generates:
    - Polars queries to extract relevant data
    - Streamlit dashboard layout
    
    Args:
        prompt: User's natural language request (e.g., "Show me sales by region and top 5 products")
        available_columns: Column names available in the dataset
        available_data: Optional sample data for semantic understanding
    
    Returns:
        Analysis plan JSON with queries and dashboard layout
    """
    
    # Semantic analysis of prompt
    request_intent = analyze_intent(prompt)
    
    # Generate Polars queries
    queries = generate_polars_queries(
        prompt,
        request_intent,
        available_columns
    )
    
    # Generate dashboard layout
    dashboard_layout = generate_dashboard_layout(
        prompt,
        request_intent,
        queries
    )
    
    plan = {
        "analysis_plan": queries,
        "dashboard_layout": dashboard_layout,
        "intent": request_intent,
        "metadata": {
            "prompt": prompt,
            "query_count": len(queries),
            "viz_count": len(dashboard_layout)
        }
    }
    
    return plan


def analyze_intent(prompt: str) -> Dict[str, Any]:
    """
    Analyze the intent of the user's prompt
    
    Returns dictionary with detected intents:
    - aggregation: sum, count, average, etc.
    - grouping: group by which columns
    - filtering: any filters detected
    - sorting: sort by what
    - visualization: what type of chart
    """
    
    prompt_lower = prompt.lower()
    
    intent = {
        "wants_aggregation": False,
        "wants_comparison": False,
        "wants_trending": False,
        "wants_ranking": False,
        "wants_filtering": False,
        "detected_metrics": [],
        "detected_dimensions": []
    }
    
    # Detect aggregation verbs
    agg_keywords = ['sum', 'total', 'count', 'average', 'mean', 'max', 'min', 'cumulative']
    if any(kw in prompt_lower for kw in agg_keywords):
        intent["wants_aggregation"] = True
        for kw in agg_keywords:
            if kw in prompt_lower:
                intent["detected_metrics"].append(kw)
    
    # Detect comparison
    comp_keywords = ['compare', 'versus', 'vs', 'vs.', 'compared to', 'difference']
    if any(kw in prompt_lower for kw in comp_keywords):
        intent["wants_comparison"] = True
    
    # Detect trending
    trend_keywords = ['trend', 'over time', 'change', 'growing', 'decreasing']
    if any(kw in prompt_lower for kw in trend_keywords):
        intent["wants_trending"] = True
    
    # Detect ranking
    rank_keywords = ['top', 'bottom', 'rank', 'best', 'worst', 'leading']
    if any(kw in prompt_lower for kw in rank_keywords):
        intent["wants_ranking"] = True
    
    return intent


def generate_polars_queries(
    prompt: str,
    intent: Dict[str, Any],
    available_columns: List[str]
) -> List[Dict[str, Any]]:
    """
    Generate Polars queries based on intent
    
    Returns list of queries with IDs that reference them in dashboard
    """
    
    queries = []
    query_id = 1
    
    prompt_lower = prompt.lower()
    
    # Query 1: Basic aggregation or grouping
    if intent["wants_aggregation"]:
        # Try to detect grouping column (region, category, product, date, etc.)
        grouping_col = detect_grouping_column(prompt_lower, available_columns)
        
        if grouping_col:
            # Group by detected column
            query = {
                "id": f"query_{query_id}",
                "description": f"Aggregated data grouped by {grouping_col}",
                "polars_code": f"""df.group_by('{grouping_col}').agg(
    pl.col('*').sum().exclude(['{grouping_col}']).suffix('_total')
).sort('{grouping_col}')"""
            }
            queries.append(query)
            query_id += 1
    
    # Query 2: Ranking (Top N)
    if intent["wants_ranking"]:
        metric_col = detect_metric_column(prompt_lower, available_columns)
        
        if metric_col:
            # Extract N from prompt (e.g., "top 5")
            n = extract_number(prompt_lower, default=5)
            
            query = {
                "id": f"query_{query_id}",
                "description": f"Top {n} by {metric_col}",
                "polars_code": f"""df.sort('{metric_col}', descending=True).head({n})"""
            }
            queries.append(query)
            query_id += 1
    
    # Query 3: Time-based (if trending detected)
    if intent["wants_trending"]:
        date_col = detect_date_column(prompt_lower, available_columns)
        
        if date_col:
            query = {
                "id": f"query_{query_id}",
                "description": f"Time series data by {date_col}",
                "polars_code": f"""df.with_columns(
    pl.col('{date_col}').dt.year().alias('year'),
    pl.col('{date_col}').dt.month().alias('month')
).group_by('year', 'month').agg(
    pl.col('*').sum().exclude(['year', 'month']).suffix('_monthly')
).sort('year', 'month')"""
            }
            queries.append(query)
            query_id += 1
    
    # Query 4: Comparison (if detected)
    if intent["wants_comparison"]:
        dim1, dim2 = detect_comparison_dimensions(prompt_lower, available_columns)
        
        if dim1 and dim2:
            query = {
                "id": f"query_{query_id}",
                "description": f"Comparison between {dim1} and {dim2}",
                "polars_code": f"""df.group_by('{dim1}', '{dim2}').agg(
    pl.col('*').sum().exclude(['{dim1}', '{dim2}']).suffix('_total')
)"""
            }
            queries.append(query)
            query_id += 1
    
    # If no specific queries generated, create a summary
    if not queries:
        query = {
            "id": "query_1",
            "description": "Data summary",
            "polars_code": "df.head(100)  # First 100 rows"
        }
        queries.append(query)
    
    return queries


def generate_dashboard_layout(
    prompt: str,
    intent: Dict[str, Any],
    queries: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """
    Generate Streamlit dashboard layout based on queries
    
    Returns list of visualization specs that Streamlit will render
    """
    
    layout = []
    viz_id = 1
    
    prompt_lower = prompt.lower()
    
    for query in queries:
        query_id = query["id"]
        
        # Determine visualization type based on intent and query
        viz_type = determine_visualization_type(query, intent, prompt_lower)
        
        # Create visualization spec
        viz = {
            "id": f"viz_{viz_id}",
            "type": viz_type,
            "data_source": query_id,
            "title": generate_title(query["description"])
        }
        
        # Add specific parameters based on type
        if viz_type == "streamlit_barchart":
            viz["params"] = {
                "x": "auto",
                "y": "auto",
                "use_container_width": True
            }
        elif viz_type == "streamlit_linechart":
            viz["params"] = {
                "use_container_width": True
            }
        elif viz_type == "streamlit_table":
            viz["params"] = {
                "use_container_width": True,
                "height": 400
            }
        
        layout.append(viz)
        viz_id += 1
    
    return layout


def determine_visualization_type(
    query: Dict[str, Any],
    intent: Dict[str, Any],
    prompt_lower: str
) -> str:
    """Determine which type of Streamlit chart to use"""
    
    # Time series → line chart
    if intent["wants_trending"] or "over time" in prompt_lower or "trend" in prompt_lower:
        return "streamlit_linechart"
    
    # Ranking/comparison → bar chart
    elif intent["wants_ranking"] or intent["wants_comparison"]:
        return "streamlit_barchart"
    
    # Aggregation with few rows → table
    elif "group by" in query["polars_code"].lower() and intent["wants_aggregation"]:
        return "streamlit_barchart"
    
    # Default → table
    else:
        return "streamlit_table"


def generate_title(description: str) -> str:
    """Generate a user-friendly title from query description"""
    # Capitalize words
    title = " ".join(word.capitalize() for word in description.split())
    return title


def detect_grouping_column(prompt: str, available_columns: List[str]) -> Optional[str]:
    """Detect which column to group by from prompt"""
    
    grouping_keywords = {
        'region': 'region',
        'zona': 'region',
        'category': 'category',
        'categoría': 'category',
        'product': 'product_name',
        'producto': 'product_name',
        'customer': 'customer_id',
        'cliente': 'customer_id',
        'date': 'order_date',
        'fecha': 'order_date',
        'month': 'order_date',
        'mes': 'order_date'
    }
    
    for keyword, col_pattern in grouping_keywords.items():
        if keyword in prompt:
            # Find matching column
            for col in available_columns:
                if col_pattern.lower() in col.lower():
                    return col
    
    return None


def detect_metric_column(prompt: str, available_columns: List[str]) -> Optional[str]:
    """Detect which column contains metrics (amounts, counts, etc.)"""
    
    metric_keywords = ['total', 'monto', 'amount', 'sales', 'ventas', 'revenue', 'quantity', 'cantidad']
    
    for col in available_columns:
        col_lower = col.lower()
        if any(kw in col_lower for kw in metric_keywords):
            return col
    
    # Default to first numeric-looking column
    return available_columns[0] if available_columns else None


def detect_date_column(prompt: str, available_columns: List[str]) -> Optional[str]:
    """Detect date column from available columns"""
    
    date_keywords = ['date', 'fecha', 'created', 'order', 'pedido', 'when', 'time']
    
    for col in available_columns:
        col_lower = col.lower()
        if any(kw in col_lower for kw in date_keywords):
            return col
    
    return None


def detect_comparison_dimensions(prompt: str, available_columns: List[str]) -> tuple:
    """Detect two dimensions to compare"""
    
    dim1 = detect_grouping_column(prompt, available_columns)
    
    # Try to find a second dimension
    other_keywords = ['by', 'vs', 'versus', 'and']
    for col in available_columns:
        if col != dim1:
            return (dim1, col) if dim1 else (available_columns[0], col)
    
    return (dim1, None)


def extract_number(prompt: str, default: int = 5) -> int:
    """Extract a number from prompt (e.g., 'top 5' → 5)"""
    
    match = re.search(r'\b(\d+)\b', prompt)
    return int(match.group(1)) if match else default
