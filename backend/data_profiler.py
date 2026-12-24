"""Perfilado de calidad de archivos CSV/XLSX con Polars.

Calcula tipos inferidos, valores faltantes, valores únicos, idioma y
posibles problemas de formato en una muestra del archivo.
"""
import polars as pl
from typing import Dict, List, Any, Optional
from langdetect import detect, LangDetectException
import json


def profile_data(file_path: str, sample_size: int = 1000) -> Dict[str, Any]:
    """
    Profile a data file (CSV or Excel) using Polars
    
    Args:
        file_path: Path to the data file
        sample_size: Number of rows to sample for analysis
    
    Returns:
        Dictionary with profile information
    """
    try:
        # Load file based on extension
        if file_path.endswith('.csv'):
            df = pl.scan_csv(file_path).head(sample_size).collect()
        elif file_path.endswith('.xlsx') or file_path.endswith('.xls'):
            df = pl.read_excel(file_path, n_rows=sample_size)
        else:
            raise ValueError("Unsupported file format. Use CSV or Excel.")
        
        profile = {
            "total_rows_in_file": None,  # Will update after full scan
            "sampled_rows": min(sample_size, df.height),
            "column_names_original": df.columns,
            "column_count": len(df.columns),
        }
        
        # Infer column types
        column_types_inferred = {}
        missing_values_pct = {}
        unique_values_sample = {}
        language_detected = {}
        potential_errors_detected = []
        
        for col in df.columns:
            # Get inferred type
            inferred_type = str(df[col].dtype)
            column_types_inferred[col] = inferred_type
            
            # Missing values percentage
            missing_count = df[col].null_count()
            missing_pct = (missing_count / df.height) * 100 if df.height > 0 else 0
            missing_values_pct[col] = round(missing_pct, 2)
            
            # Sample unique values
            unique_vals = df[col].unique().to_list()
            if len(unique_vals) > 10:
                unique_vals = unique_vals[:10]
            unique_values_sample[col] = unique_vals
            
            # Language detection for text columns
            if inferred_type in ['String', 'Utf8']:
                lang_detection = detect_language_in_column(df[col])
                if lang_detection:
                    language_detected[col] = lang_detection
            
            # Detect potential errors
            errors = detect_column_errors(col, df[col], inferred_type)
            if errors:
                potential_errors_detected.extend(errors)
        
        profile["column_types_inferred"] = column_types_inferred
        profile["missing_values_pct"] = missing_values_pct
        profile["unique_values_sample"] = unique_values_sample
        profile["language_detected"] = language_detected
        profile["potential_errors_detected"] = potential_errors_detected
        
        return profile
    
    except Exception as e:
        return {
            "error": str(e),
            "file_path": file_path
        }


def detect_language_in_column(series: pl.Series, sample_size: int = 100) -> Optional[Dict[str, float]]:
    """
    Detect language in a text column using langdetect
    
    Returns:
        Dictionary with language codes and their frequencies (%)
    """
    try:
        # Take non-null values
        non_null_values = series.drop_nulls().to_list()
        
        if not non_null_values:
            return None
        
        # Sample for language detection
        sample = non_null_values[:min(sample_size, len(non_null_values))]
        
        lang_counts = {}
        detected_count = 0
        
        for value in sample:
            if isinstance(value, str) and len(value.strip()) > 0:
                try:
                    lang = detect(value)
                    lang_counts[lang] = lang_counts.get(lang, 0) + 1
                    detected_count += 1
                except LangDetectException:
                    pass
        
        if detected_count == 0:
            return None
        
        # Convert to percentages
        lang_percentages = {
            lang: round((count / detected_count) * 100, 1)
            for lang, count in lang_counts.items()
        }
        
        return lang_percentages
    
    except Exception:
        return None


def detect_column_errors(column_name: str, series: pl.Series, inferred_type: str) -> List[str]:
    """
    Detect potential data quality issues in a column
    
    Returns:
        List of error messages detected
    """
    errors = []
    non_null_sample = series.drop_nulls().head(100).to_list()
    
    if not non_null_sample:
        return errors
    
    # Check for currency symbols in numeric columns
    if inferred_type == 'String':
        string_sample = [str(v) for v in non_null_sample]
        if any('$' in v or '€' in v or '£' in v for v in string_sample):
            errors.append(
                f"Columna '{column_name}' contiene símbolos de moneda ($, €, £). "
                f"Posible campo numérico con formato incorrecto."
            )
        
        # Check for leading/trailing whitespace
        if any(v != v.strip() for v in string_sample if isinstance(v, str)):
            errors.append(
                f"Columna '{column_name}' contiene espacios en blanco al inicio/fin."
            )
        
        # Check for inconsistent date formats
        if any(
            any(c in v for c in ['/', '-', '\\'])
            for v in string_sample if isinstance(v, str)
        ):
            errors.append(
                f"Columna '{column_name}' puede contener fechas con formato inconsistente."
            )
    
    # Check for mixed types (should be all same type)
    if inferred_type == 'String':
        sample_types = set(type(v).__name__ for v in non_null_sample)
        if len(sample_types) > 1:
            errors.append(
                f"Columna '{column_name}' contiene tipos de datos mezclados: {sample_types}"
            )
    
    return errors
