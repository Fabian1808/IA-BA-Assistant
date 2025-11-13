"""
Quick Reference - Data Models JSON Examples
Copy-paste templates for understanding the data structures
"""

# ==================== USER & AUTH ====================

REGISTER_REQUEST = {
    "username": "juan_analista",
    "email": "juan@empresa.com",
    "password": "SecurePassword123!",
    "full_name": "Juan Pérez García"
}

LOGIN_REQUEST = {
    "username": "juan_analista",
    "password": "SecurePassword123!"
}

AUTH_RESPONSE = {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "user_id": 1
}

# ==================== PROJECT ====================

CREATE_PROJECT_REQUEST = {
    "project_name": "Análisis Ventas 2024",
    "description": "Análisis mensual de desempeño de ventas por región"
}

PROJECT_RESPONSE = {
    "id": 1,
    "project_name": "Análisis Ventas 2024",
    "description": "Análisis mensual de desempeño de ventas por región",
    "created_at": "2024-11-11T10:30:00Z",
    "updated_at": "2024-11-11T10:30:00Z"
}

# ==================== FILE UPLOAD ====================

UPLOAD_FILE_RESPONSE = {
    "file_id": 5,
    "filename": "ventas_nov_2024.csv",
    "upload_status": "success",
    "profile": {
        "total_rows_in_file": None,
        "sampled_rows": 1000,
        "column_names_original": [
            "identificador",
            "Monto",
            "Region",
            "Fecha Pedido",
            "Producto",
            "Cantidad"
        ],
        "column_count": 6,
        "column_types_inferred": {
            "identificador": "String",
            "Monto": "String",
            "Region": "String",
            "Fecha Pedido": "String",
            "Producto": "String",
            "Cantidad": "Int64"
        },
        "missing_values_pct": {
            "identificador": 0.0,
            "Monto": 2.5,
            "Region": 1.2,
            "Fecha Pedido": 0.0,
            "Producto": 0.0,
            "Cantidad": 0.0
        },
        "unique_values_sample": {
            "Region": ["Norte", "Sur", "Este", "Oeste"],
            "Producto": ["Laptop", "Mouse", "Teclado", "Monitor", "Escritorio"]
        },
        "language_detected": {
            "identificador": {"es": 95.0, "en": 5.0},
            "Region": {"es": 100.0}
        },
        "potential_errors_detected": [
            "Columna 'Monto' contiene símbolos de moneda ($, €, £). Posible campo numérico con formato incorrecto.",
            "Columna 'Region' contiene espacios en blanco al inicio/fin.",
            "Columna 'Fecha Pedido' puede contener fechas con formato inconsistente."
        ]
    }
}

# ==================== ETL PLAN ====================

ETL_PLAN_GENERATED = {
    "plan_id": 3,
    "plan": {
        "pipeline_name": "Limpieza_Ventas",
        "version": 1,
        "column_mapping": {
            "identificador": "customer_id",
            "Monto": "total_amount",
            "Region": "region",
            "Fecha Pedido": "order_date",
            "Producto": "product_name",
            "Cantidad": "quantity"
        },
        "steps": [
            {
                "action": "trim_whitespace",
                "columns": ["region"],
                "description": "Remove leading/trailing whitespace from all text columns"
            },
            {
                "action": "convert_to_numeric",
                "columns": ["total_amount"],
                "params": {
                    "remove_chars": "$€£,",
                    "errors": "null"
                },
                "description": "Remove currency symbols and convert to numeric"
            },
            {
                "action": "unify_date_format",
                "columns": ["order_date"],
                "params": {
                    "target_format": "%Y-%m-%d"
                },
                "description": "Standardize date format to YYYY-MM-DD",
                "validation_required": True
            },
            {
                "action": "impute_missing",
                "columns": ["total_amount"],
                "missing_percentage": 2.5,
                "params": {
                    "strategy": "median"
                },
                "description": "Impute 2.5% missing values using median strategy",
                "validation_required": True
            },
            {
                "action": "remove_duplicates",
                "description": "Remove exact duplicate rows",
                "validation_required": False
            },
            {
                "action": "rename_columns",
                "column_mapping": {
                    "identificador": "customer_id",
                    "Monto": "total_amount",
                    "Region": "region",
                    "Fecha Pedido": "order_date",
                    "Producto": "product_name",
                    "Cantidad": "quantity"
                },
                "description": "Rename columns to canonical schema"
            }
        ],
        "metadata": {
            "total_columns": 6,
            "sampled_rows": 1000,
            "errors_detected": 3,
            "languages_detected": ["es"]
        }
    },
    "message": "Plan generated successfully. Review and execute when ready."
}

# User corrects the plan - changes strategy from median to forward_fill
ETL_PLAN_UPDATED = {
    "pipeline_name": "Limpieza_Ventas_v2",
    "version": 2,
    "column_mapping": {
        "identificador": "customer_id",
        "Monto": "total_amount",
        "Region": "region",
        "Fecha Pedido": "order_date",
        "Producto": "product_name",
        "Cantidad": "quantity"
    },
    "steps": [
        # ... same as above but with changed impute strategy
        {
            "action": "impute_missing",
            "columns": ["total_amount"],
            "missing_percentage": 2.5,
            "params": {
                "strategy": "forward_fill"  # Changed by user
            },
            "description": "Impute 2.5% missing values using forward_fill strategy",
            "validation_required": True
        },
        # ... rest of steps
    ]
}

ETL_EXECUTE_RESPONSE = {
    "success": True,
    "plan_id": 3,
    "output_parquet_path": "backend/processed_data/1/1/data_v1_20241111_143025.parquet",
    "execution_log": [
        {
            "action": "trim_whitespace",
            "status": "success",
            "description": "Remove leading/trailing whitespace from all text columns",
            "rows_after": 1000
        },
        {
            "action": "convert_to_numeric",
            "status": "success",
            "description": "Remove currency symbols and convert to numeric",
            "rows_after": 1000
        },
        {
            "action": "unify_date_format",
            "status": "success",
            "description": "Standardize date format to YYYY-MM-DD",
            "rows_after": 1000
        },
        {
            "action": "impute_missing",
            "status": "success",
            "description": "Impute 2.5% missing values using forward_fill strategy",
            "rows_after": 1000
        },
        {
            "action": "remove_duplicates",
            "status": "success",
            "description": "Remove exact duplicate rows",
            "rows_after": 985
        },
        {
            "action": "rename_columns",
            "status": "success",
            "description": "Rename columns to canonical schema",
            "rows_after": 985
        }
    ],
    "statistics": {
        "original_rows": 1000,
        "final_rows": 985,
        "rows_removed": 15,
        "original_columns": 6,
        "final_columns": 6
    }
}

# ==================== ANALYSIS (Fase 2) ====================

ANALYSIS_PROMPT = "Muéstrame las ventas por región y un top 5 de productos"

ANALYSIS_PLAN = {
    "analysis_plan": [
        {
            "id": "query_1",
            "description": "Agregated data grouped by region",
            "polars_code": """df.group_by('region').agg(
    pl.col('*').sum().exclude(['region']).suffix('_total')
).sort('region')"""
        },
        {
            "id": "query_2",
            "description": "Top 5 by total_amount",
            "polars_code": """df.sort('total_amount', descending=True).head(5)"""
        }
    ],
    "dashboard_layout": [
        {
            "id": "viz_1",
            "type": "streamlit_barchart",
            "data_source": "query_1",
            "title": "Agregated Data Grouped By Region",
            "params": {
                "x": "auto",
                "y": "auto",
                "use_container_width": True
            }
        },
        {
            "id": "viz_2",
            "type": "streamlit_table",
            "data_source": "query_2",
            "title": "Top 5 By Total Amount",
            "params": {
                "use_container_width": True,
                "height": 400
            }
        }
    ],
    "intent": {
        "wants_aggregation": True,
        "wants_comparison": False,
        "wants_trending": False,
        "wants_ranking": True,
        "wants_filtering": False,
        "detected_metrics": ["sum"],
        "detected_dimensions": ["region", "product_name"]
    },
    "metadata": {
        "prompt": "Muéstrame las ventas por región y un top 5 de productos",
        "query_count": 2,
        "viz_count": 2
    }
}

# ==================== RAG QUESTION ====================

RAG_QUESTION = "¿Por qué bajaron las ventas en el Norte?"

RAG_RESPONSE = {
    "question": "¿Por qué bajaron las ventas en el Norte?",
    "response": """Según los datos por región:
1. Norte: $125,000
2. Sur: $185,000
3. Este: $210,000

El Norte tiene ventas más bajas comparado con otras regiones. 
Basándome en los datos disponibles, las ventas en el Norte representan el 23% 
del total regional. Para una análisis más profundo sobre las causas, 
necesitaría información adicional sobre campañas, inventario o factores externos.""",
    "confidence": 0.75,
    "context_queries": [
        "Overall business metrics",
        "Metrics by region",
        "Region metrics over time"
    ],
    "context_data": {
        "context_overall": [
            {
                "sales_total": 530000,
                "transactions": 985,
                "avg_transaction": 538.27
            }
        ],
        "context_by_region": [
            {
                "region": "Este",
                "sales_total": 210000
            },
            {
                "region": "Sur",
                "sales_total": 185000
            },
            {
                "region": "Norte",
                "sales_total": 125000
            },
            {
                "region": "Oeste",
                "sales_total": 10000
            }
        ]
    },
    "reasoning": "Analyzed regional metrics to explain performance",
    "similar_feedback": []
}

# User provides feedback - marks response as incorrect
FEEDBACK_ANALYSIS_REQUEST = {
    "question": "¿Por qué bajaron las ventas en el Norte?",
    "ai_response": "El Norte tiene ventas más bajas...",
    "is_correct": False,
    "corrected_response": "Las ventas bajaron porque perdimos el contrato con el principal cliente en la región a finales de octubre."
}

# Backend saves feedback for RLHF learning
FEEDBACK_ANALYSIS_SAVED = {
    "id": 42,
    "user_id": 1,
    "project_id": 1,
    "question": "¿Por qué bajaron las ventas en el Norte?",
    "ai_response": "El Norte tiene ventas más bajas...",
    "ai_is_correct": False,
    "corrected_response": "Las ventas bajaron porque perdimos el contrato con el principal cliente en la región a finales de octubre.",
    "created_at": "2024-11-11T14:35:22Z"
}

# ==================== PARQUET SCHEMA ====================

PARQUET_SCHEMA = {
    "columns": [
        {"name": "customer_id", "dtype": "String"},
        {"name": "total_amount", "dtype": "Float64"},
        {"name": "region", "dtype": "String"},
        {"name": "order_date", "dtype": "Date"},
        {"name": "product_name", "dtype": "String"},
        {"name": "quantity", "dtype": "Int64"}
    ],
    "row_count": 985,
    "compressed_size_mb": 2.4,
    "storage_path": "backend/processed_data/1/1/data_v1_20241111_143025.parquet"
}

# ==================== FEEDBACK HISTORY (RLHF) ====================

FEEDBACK_HISTORY = [
    {
        "id": 42,
        "question": "¿Por qué bajaron las ventas en el Norte?",
        "ai_response": "El Norte tiene ventas más bajas porque...",
        "ai_is_correct": False,
        "corrected_response": "Las ventas bajaron porque perdimos el contrato con cliente X.",
        "created_at": "2024-11-11T14:35:22Z"
    },
    {
        "id": 41,
        "question": "¿Cuál es el producto más vendido?",
        "ai_response": "Mouse (10 unidades)",
        "ai_is_correct": False,
        "corrected_response": "Laptop (15 unidades)",
        "created_at": "2024-11-11T13:20:15Z"
    }
]

# When user asks similar question, system finds similar_feedback
SIMILAR_FEEDBACK_RETRIEVED = [
    {
        "original_question": "¿Por qué bajaron las ventas en el Norte?",
        "correction": "Las ventas bajaron porque perdimos el contrato con cliente X.",
        "note": "Similar question was corrected by analyst"
    }
]

# ==================== DATABASE MODELS ====================

USER_RECORD = {
    "id": 1,
    "username": "juan_analista",
    "email": "juan@empresa.com",
    "full_name": "Juan Pérez García",
    "is_active": True,
    "created_at": "2024-11-11T09:00:00Z",
    "updated_at": "2024-11-11T09:00:00Z"
}

PROJECT_RECORD = {
    "id": 1,
    "user_id": 1,
    "project_name": "Análisis Ventas 2024",
    "description": "Análisis mensual de desempeño de ventas por región",
    "created_at": "2024-11-11T09:15:00Z",
    "updated_at": "2024-11-11T09:15:00Z"
}

DATA_FILE_RECORD = {
    "id": 5,
    "user_id": 1,
    "project_id": 1,
    "filename": "uuid_ventas_nov_2024.csv",
    "original_filename": "ventas_nov_2024.csv",
    "file_path": "backend/uploads/1/1/uuid_ventas_nov_2024.csv",
    "file_type": "csv",
    "file_size_bytes": 125000,
    "row_count": 1000,
    "created_at": "2024-11-11T10:30:00Z"
}

ETL_PLAN_RECORD = {
    "id": 3,
    "user_id": 1,
    "project_id": 1,
    "data_file_id": 5,
    "plan_name": "Limpieza_Ventas",
    "version": 2,
    "is_active": True,
    "plan_json": {
        "pipeline_name": "Limpieza_Ventas_v2",
        "version": 2,
        "column_mapping": {},
        "steps": []
    },
    "executed_count": 3,
    "last_executed_at": "2024-11-11T14:20:00Z",
    "output_parquet_path": "backend/processed_data/1/1/data_v1_20241111_143025.parquet",
    "created_at": "2024-11-11T11:00:00Z",
    "updated_at": "2024-11-11T14:35:00Z"
}
