"""
RAG Engine - Fase 2
Retrieval-Augmented Generation with grounded responses
Uses historical feedback to improve analysis (RLHF)
"""
import polars as pl
from typing import Dict, List, Any, Optional, Tuple
import json


class RAGEngine:
    """
    RAG Engine for generating grounded responses
    
    Flow:
    1. User asks question (e.g., "Why did sales drop in the North?")
    2. Engine generates Polars queries to get context
    3. Engine executes queries and retrieves data
    4. Engine generates response based on data (grounded)
    5. User provides feedback (👍/👎)
    6. Feedback is stored and used for future questions (RLHF)
    """
    
    def __init__(self, parquet_path: str, feedback_history: Optional[List[Dict]] = None):
        """
        Initialize RAG Engine
        
        Args:
            parquet_path: Path to processed Parquet file
            feedback_history: Historical feedback for RLHF
        """
        self.parquet_path = parquet_path
        self.df = None
        self.feedback_history = feedback_history or []
        
        # Load data
        try:
            self.df = pl.read_parquet(parquet_path)
        except Exception as e:
            print(f"Warning: Could not load Parquet file: {e}")
    
    def answer_question(self, question: str) -> Dict[str, Any]:
        """
        Answer a business question using RAG
        
        Process:
        1. Analyze question intent
        2. Generate relevant Polars queries
        3. Execute queries to get context
        4. Generate grounded response
        5. Return response with confidence
        
        Returns:
            Dictionary with response, queries executed, and context used
        """
        
        if self.df is None:
            return {
                "response": "No data available",
                "confidence": 0.0,
                "error": "Data not loaded"
            }
        
        # Step 1: Analyze question intent
        intent = self.analyze_question_intent(question)
        
        # Step 2: Generate queries
        queries = self.generate_context_queries(question, intent)
        
        # Step 3: Execute queries and get context
        context = self.execute_queries(queries)
        
        # Step 4: Generate response
        response = self.generate_grounded_response(question, intent, context)
        
        # Step 5: Check RLHF feedback history for similar questions
        similar_feedback = self.find_similar_feedback(question)
        
        return {
            "question": question,
            "response": response["text"],
            "confidence": response["confidence"],
            "context_queries": [q["description"] for q in queries],
            "context_data": context,
            "reasoning": response.get("reasoning", ""),
            "similar_feedback": similar_feedback
        }
    
    def analyze_question_intent(self, question: str) -> Dict[str, Any]:
        """
        Analyze question intent to guide query generation
        
        Returns:
            Dictionary with detected intent (why, what, when, etc.)
        """
        
        question_lower = question.lower()
        
        intent = {
            "question_type": "what",  # what, why, how, when
            "time_comparison": False,
            "region_analysis": False,
            "product_analysis": False,
            "performance_metric": None,
            "entities_mentioned": []
        }
        
        # Detect question type
        if question_lower.startswith(("why", "por qué")):
            intent["question_type"] = "why"
        elif question_lower.startswith(("how", "cómo", "how much", "how many")):
            intent["question_type"] = "how"
        elif question_lower.startswith(("when", "cuándo")):
            intent["question_type"] = "when"
        
        # Detect key entities
        if any(w in question_lower for w in ["region", "zona", "north", "norte", "south", "sur"]):
            intent["region_analysis"] = True
        
        if any(w in question_lower for w in ["product", "producto", "item"]):
            intent["product_analysis"] = True
        
        # Detect time comparison
        if any(w in question_lower for w in ["last", "previous", "before", "after", "vs", "versus", "increase", "decrease"]):
            intent["time_comparison"] = True
        
        return intent
    
    def generate_context_queries(self, question: str, intent: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate Polars queries to retrieve context
        
        Based on question type, generates relevant queries
        """
        
        queries = []
        question_lower = question.lower()
        
        # Query 1: Overall metric (e.g., total sales)
        queries.append({
            "id": "context_overall",
            "description": "Overall business metrics",
            "polars_code": """df.select([
    pl.col('*').sum().exclude(['customer_id', 'product_name', 'region']).suffix('_total')
])"""
        })
        
        # Query 2: By Region (if region mentioned)
        if intent["region_analysis"]:
            queries.append({
                "id": "context_by_region",
                "description": "Metrics by region",
                "polars_code": """df.group_by('region').agg(
    pl.col('*').sum().exclude(['region']).suffix('_total')
).sort('region')"""
            })
            
            # Query 3: Region trend (if time comparison)
            if intent["time_comparison"]:
                queries.append({
                    "id": "context_region_trend",
                    "description": "Region metrics over time",
                    "polars_code": """df.group_by('region', 'order_date').agg(
    pl.col('total_amount').sum().alias('daily_sales')
).sort('order_date')"""
                })
        
        # Query 4: By Product (if product mentioned)
        if intent["product_analysis"]:
            queries.append({
                "id": "context_by_product",
                "description": "Metrics by product",
                "polars_code": """df.group_by('product_name').agg(
    pl.col('total_amount').sum().alias('sales'),
    pl.col('customer_id').count().alias('transactions')
).sort('sales', descending=True).head(10)"""
            })
        
        return queries
    
    def execute_queries(self, queries: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Execute Polars queries against the dataframe
        
        Returns:
            Dictionary with results for each query
        """
        
        context = {}
        
        for query in queries:
            try:
                # Execute the Polars code
                result = eval(query["polars_code"], {"df": self.df, "pl": pl})
                
                # Convert to dict for JSON serialization
                if isinstance(result, pl.DataFrame):
                    context[query["id"]] = result.to_dicts()
                else:
                    context[query["id"]] = result
            
            except Exception as e:
                context[query["id"]] = {"error": str(e)}
        
        return context
    
    def generate_grounded_response(
        self,
        question: str,
        intent: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Dict[str, str]:
        """
        Generate a response grounded in the retrieved context
        
        CRITICAL RULE: Only use data from context, never make up information
        If answer is not in data, respond: "No tengo esa información en los datos"
        
        Returns:
            Dictionary with response text, confidence, and reasoning
        """
        
        question_lower = question.lower()
        
        # Check if we have context
        if not context or all("error" in v for v in context.values()):
            return {
                "text": "No pude recuperar los datos necesarios para responder tu pregunta. Intenta reformulearla.",
                "confidence": 0.0,
                "reasoning": "No context data retrieved"
            }
        
        response_text = ""
        confidence = 0.7
        reasoning = ""
        
        # Generate response based on intent and context
        
        # WHY questions - explain trends/drops
        if intent["question_type"] == "why":
            if intent["region_analysis"]:
                # Try to explain region performance
                by_region = context.get("context_by_region", [])
                if by_region and isinstance(by_region, list):
                    response_text = self._explain_region_performance(by_region, question_lower)
                    reasoning = "Analyzed regional metrics to explain performance"
            else:
                response_text = "Basándome en los datos disponibles, "
        
        # WHAT questions - provide metrics
        elif intent["question_type"] == "what":
            overall = context.get("context_overall", [])
            if overall and isinstance(overall, list) and len(overall) > 0:
                metrics = overall[0]
                response_text = self._format_metrics_response(metrics)
                reasoning = "Reported key metrics from data"
        
        # HOW questions - explain values
        elif intent["question_type"] == "how":
            response_text = "Los datos muestran que "
        
        # Fallback: If we couldn't generate specific answer
        if not response_text:
            response_text = "No tengo esa información específica en los datos proporcionados. " + \
                          "Puedo mostrar estadísticas generales si lo necesitas."
            confidence = 0.3
        
        return {
            "text": response_text,
            "confidence": min(1.0, confidence),
            "reasoning": reasoning
        }
    
    def _explain_region_performance(self, region_data: List[Dict], question: str) -> str:
        """Explain regional performance based on data"""
        
        if not region_data:
            return "No hay datos regionales disponibles."
        
        response = "Según los datos por región: "
        
        # Sort by sales descending
        sorted_regions = sorted(region_data, key=lambda x: x.get('sales_total', 0), reverse=True)
        
        for i, region in enumerate(sorted_regions[:3], 1):
            region_name = region.get('region', 'Desconocida')
            sales = region.get('sales_total', 0)
            response += f"\n{i}. {region_name}: ${sales:,.0f}"
        
        response += "\n\nEstas cifras reflejan el desempeño actual según el dataset."
        
        return response
    
    def _format_metrics_response(self, metrics: Dict[str, Any]) -> str:
        """Format metrics into readable response"""
        
        response = "Métricas clave: "
        
        for key, value in metrics.items():
            if isinstance(value, (int, float)):
                response += f"\n- {key}: {value:,.2f}"
        
        return response
    
    def find_similar_feedback(self, question: str) -> List[Dict[str, Any]]:
        """
        Find similar questions in feedback history
        
        Uses simple string matching for demonstration
        In production, would use vector similarity
        """
        
        similar = []
        question_words = set(question.lower().split())
        
        for feedback in self.feedback_history:
            if not feedback.get("ai_is_correct"):  # Only show corrected feedback
                feedback_words = set(feedback.get("question", "").lower().split())
                
                # Simple similarity metric
                overlap = len(question_words & feedback_words)
                if overlap >= 3:  # At least 3 words in common
                    similar.append({
                        "original_question": feedback["question"],
                        "correction": feedback.get("corrected_response"),
                        "note": "Similar question was corrected by analyst"
                    })
        
        return similar[:2]  # Return top 2 similar


def create_rag_response_with_feedback(
    question: str,
    rag_answer: Dict[str, Any],
    user_feedback_is_correct: bool,
    corrected_response: Optional[str] = None
) -> Dict[str, Any]:
    """
    Create a response with feedback tracking (RLHF)
    
    This stores the feedback for learning on future questions
    """
    
    feedback_record = {
        "question": question,
        "ai_response": rag_answer["response"],
        "ai_is_correct": user_feedback_is_correct,
        "corrected_response": corrected_response,
        "timestamp": None  # Will be set by backend
    }
    
    return feedback_record
