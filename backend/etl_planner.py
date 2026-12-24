"""Generador determinista de planes ETL a partir de un perfil de datos.

Usa heurísticas explícitas de nombres y tipos de columna; no hay LLM.
"""
import json
import re
from typing import Dict, List, Any, Optional


def generate_etl_plan(profile_json: Dict[str, Any], plan_name: str = "Auto_Limpieza") -> Dict[str, Any]:
    """Genera un plan ETL a partir de un perfil de datos.

    Construye, con reglas explícitas:
    - column_mapping: mapeo semántico a un esquema canónico
    - steps: acciones de transformación para Polars

    Args:
        profile_json: salida de data_profiler.profile_data()
        plan_name: nombre del plan

    Returns:
        Diccionario con el plan ETL
    """
    
    if "error" in profile_json:
        return {
            "error": profile_json["error"],
            "status": "failed"
        }
    
    # STEP 1: Generate semantic column mapping
    column_mapping = generate_column_mapping(
        profile_json.get("column_names_original", [])
    )
    
    # STEP 2: Generate transformation steps based on errors and types
    steps = generate_transformation_steps(
        column_mapping,
        profile_json.get("column_types_inferred", {}),
        profile_json.get("missing_values_pct", {}),
        profile_json.get("potential_errors_detected", []),
        profile_json.get("language_detected", {})
    )
    
    # STEP 3: Build the plan
    plan = {
        "pipeline_name": plan_name,
        "version": 1,
        "column_mapping": column_mapping,
        "steps": steps,
        "metadata": {
            "total_columns": profile_json.get("column_count", 0),
            "sampled_rows": profile_json.get("sampled_rows", 0),
            "errors_detected": len(profile_json.get("potential_errors_detected", [])),
            "languages_detected": list(profile_json.get("language_detected", {}).keys())
        }
    }
    
    return plan


def generate_column_mapping(column_names: List[str]) -> Dict[str, str]:
    """
    Generate semantic mapping from original column names to canonical schema
    
    Uses heuristics to detect column semantics:
    - "identificador", "id", "customer_id" → "customer_id"
    - "monto", "amount", "total", "ventas" → "total_amount"
    - "region", "zona", "área" → "region"
    - "fecha", "date", "created_at" → "order_date"
    - "descripción", "producto", "name" → "product_name"
    """
    
    mapping: Dict[str, str] = {}
    used_targets: Dict[str, int] = {}

    for col in column_names:
        normalized = _strip_accents(col.lower().strip())
        tokens = set(re.split(r"[^a-z0-9]+", normalized))

        # El orden importa: "Fecha Pedido" debe ser fecha, no una columna ID.
        if tokens & {"fecha", "date", "created", "order", "pedido", "when"}:
            mapped_name = "order_date"
        elif tokens & {"monto", "amount", "total", "ventas", "ingresos", "precio", "valor"}:
            mapped_name = "total_amount"
        elif tokens & {"region", "zona", "area", "location", "ubicacion", "pais"}:
            mapped_name = "region"
        elif tokens & {"producto", "product", "nombre", "name", "descripcion", "description"}:
            mapped_name = "product_name"
        elif tokens & {"cantidad", "quantity", "units", "unidades"}:
            mapped_name = "quantity"
        elif tokens & {"categoria", "category", "tipo", "type", "clase"}:
            mapped_name = "category"
        elif tokens & {"id", "identificador", "customer", "cliente", "codigo"}:
            mapped_name = "customer_id"
        else:
            mapped_name = re.sub(r"[^a-z0-9]+", "_", normalized).strip("_") or "columna"

        # Garantiza nombres destino únicos aunque dos columnas caigan en la
        # misma categoría semántica.
        count = used_targets.get(mapped_name, 0) + 1
        used_targets[mapped_name] = count
        if count > 1:
            mapped_name = f"{mapped_name}_{count}"

        mapping[col] = mapped_name

    return mapping


def _strip_accents(text: str) -> str:
    replacements = str.maketrans(
        "áéíóúüñàèìòù", "aeiouunaeiou"
    )
    return text.translate(replacements)


def generate_transformation_steps(
    column_mapping: Dict[str, str],
    column_types: Dict[str, str],
    missing_values: Dict[str, float],
    errors_detected: List[str],
    language_detected: Dict[str, Dict[str, float]]
) -> List[Dict[str, Any]]:
    """
    Generate transformation steps based on data profile
    
    Returns list of transformation actions to execute with Polars
    """
    
    steps = []
    processed_columns = set()
    
    # RULE 1: Trim whitespace from all string columns
    string_cols = [
        orig_col for orig_col, col_type in column_types.items()
        if col_type in ['String', 'Utf8']
    ]
    if string_cols:
        steps.append({
            "action": "trim_whitespace",
            "columns": [column_mapping[col] for col in string_cols],
            "description": "Remove leading/trailing whitespace from all text columns"
        })
        processed_columns.update(string_cols)
    
    # RULE 2: Handle currency symbols → numeric conversion
    currency_columns = [
        col for col in column_mapping.keys()
        if any('$' in err or '€' in err or '£' in err for err in errors_detected if col in err)
    ]
    if currency_columns:
        steps.append({
            "action": "convert_to_numeric",
            "columns": [column_mapping[col] for col in currency_columns],
            "params": {
                "remove_chars": "$€£,",
                "errors": "null"
            },
            "description": "Remove currency symbols and convert to numeric"
        })
        processed_columns.update(currency_columns)
    
    # RULE 3: Date format unification
    date_columns = [
        col for col, mapped in column_mapping.items()
        if 'date' in mapped.lower()
    ]
    if date_columns:
        steps.append({
            "action": "unify_date_format",
            "columns": [column_mapping[col] for col in date_columns],
            "params": {
                "target_format": "%Y-%m-%d"
            },
            "description": "Standardize date format to YYYY-MM-DD",
            "validation_required": True
        })
        processed_columns.update(date_columns)
    
    # RULE 4: Impute missing values
    for col, missing_pct in missing_values.items():
        if missing_pct > 5:  # More than 5% missing
            mapped_col = column_mapping[col]
            col_type = column_types.get(col, 'String')
            
            if col_type in ['String', 'Utf8']:
                strategy = "forward_fill"
                impute_params = {"strategy": strategy}
            elif col_type in ['Int64', 'Float64']:
                strategy = "median"
                impute_params = {"strategy": strategy}
            else:
                strategy = "forward_fill"
                impute_params = {"strategy": strategy}
            
            steps.append({
                "action": "impute_missing",
                "columns": [mapped_col],
                "missing_percentage": missing_pct,
                "params": impute_params,
                "description": f"Impute {missing_pct}% missing values using {strategy} strategy",
                "validation_required": True
            })
            processed_columns.add(col)
    
    # RULE 5: Remove duplicates
    steps.append({
        "action": "remove_duplicates",
        "description": "Remove exact duplicate rows",
        "validation_required": False
    })
    
    # RULE 6: Rename columns according to mapping
    rename_map = {
        orig: mapped
        for orig, mapped in column_mapping.items()
        if orig != mapped
    }
    if rename_map:
        steps.append({
            "action": "rename_columns",
            "column_mapping": rename_map,
            "description": "Rename columns to canonical schema"
        })
    
    return steps


def parse_etl_plan(plan_json: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate and parse an ETL plan
    
    Returns the same plan if valid, or error message if invalid
    """
    try:
        required_fields = ["pipeline_name", "version", "column_mapping", "steps"]
        
        for field in required_fields:
            if field not in plan_json:
                return {"error": f"Missing required field: {field}"}
        
        # Validate steps have required fields
        for i, step in enumerate(plan_json.get("steps", [])):
            if "action" not in step:
                return {"error": f"Step {i} missing 'action' field"}
        
        return {"valid": True, "plan": plan_json}
    
    except Exception as e:
        return {"error": str(e)}
