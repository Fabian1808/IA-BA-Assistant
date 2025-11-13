"""
ETL Core - Execution engine for ETL plans using Polars
Ultra-fast data transformations with Parquet storage
"""
import polars as pl
from typing import Dict, List, Any, Optional
import os
from pathlib import Path


def execute_etl_plan(
    input_file_path: str,
    plan_json: Dict[str, Any],
    output_dir: str
) -> Dict[str, Any]:
    """
    Execute an ETL plan against a data file
    
    Args:
        input_file_path: Path to source file (CSV, Excel)
        plan_json: ETL plan with column_mapping and steps
        output_dir: Directory to save processed Parquet
    
    Returns:
        Dictionary with execution results
    """
    
    try:
        # STEP 1: Load data with Polars
        df = load_data(input_file_path)
        
        if df is None:
            return {
                "success": False,
                "error": f"Failed to load file: {input_file_path}"
            }
        
        original_row_count = df.height
        original_col_count = len(df.columns)
        
        # STEP 2: Apply column mapping
        column_mapping = plan_json.get("column_mapping", {})
        if column_mapping:
            # Rename columns
            for orig_col, new_col in column_mapping.items():
                if orig_col in df.columns and orig_col != new_col:
                    df = df.rename({orig_col: new_col})
        
        # STEP 3: Execute transformation steps
        execution_log = []
        
        for step in plan_json.get("steps", []):
            result = execute_step(df, step)
            
            if "error" in result:
                return {
                    "success": False,
                    "error": f"Step '{step.get('action')}' failed: {result['error']}",
                    "execution_log": execution_log
                }
            
            df = result["dataframe"]
            execution_log.append(result["log_entry"])
        
        # STEP 4: Save to Parquet
        final_row_count = df.height
        output_path = save_to_parquet(df, output_dir)
        
        if output_path is None:
            return {
                "success": False,
                "error": "Failed to save processed data to Parquet"
            }
        
        return {
            "success": True,
            "output_parquet_path": output_path,
            "execution_log": execution_log,
            "statistics": {
                "original_rows": original_row_count,
                "final_rows": final_row_count,
                "rows_removed": original_row_count - final_row_count,
                "original_columns": original_col_count,
                "final_columns": len(df.columns)
            }
        }
    
    except Exception as e:
        return {
            "success": False,
            "error": f"Execution failed: {str(e)}"
        }


def load_data(file_path: str) -> Optional[pl.DataFrame]:
    """Load data file (CSV or Excel) with Polars"""
    try:
        if file_path.endswith('.csv'):
            return pl.read_csv(file_path)
        elif file_path.endswith('.xlsx') or file_path.endswith('.xls'):
            return pl.read_excel(file_path)
        else:
            return None
    except Exception:
        return None


def execute_step(df: pl.DataFrame, step: Dict[str, Any]) -> Dict[str, Any]:
    """
    Execute a single ETL step
    
    Returns:
        Dictionary with transformed dataframe and log entry
    """
    
    action = step.get("action")
    
    try:
        if action == "trim_whitespace":
            df = trim_whitespace(df, step.get("columns", []))
        
        elif action == "convert_to_numeric":
            df = convert_to_numeric(
                df,
                step.get("columns", []),
                step.get("params", {})
            )
        
        elif action == "unify_date_format":
            df = unify_date_format(
                df,
                step.get("columns", []),
                step.get("params", {})
            )
        
        elif action == "impute_missing":
            df = impute_missing(
                df,
                step.get("columns", []),
                step.get("params", {})
            )
        
        elif action == "remove_duplicates":
            df = remove_duplicates(df)
        
        elif action == "rename_columns":
            df = rename_columns(df, step.get("column_mapping", {}))
        
        else:
            return {
                "error": f"Unknown action: {action}"
            }
        
        return {
            "dataframe": df,
            "log_entry": {
                "action": action,
                "status": "success",
                "description": step.get("description", ""),
                "rows_after": df.height
            }
        }
    
    except Exception as e:
        return {
            "error": str(e)
        }


def trim_whitespace(df: pl.DataFrame, columns: List[str]) -> pl.DataFrame:
    """Trim leading/trailing whitespace from text columns"""
    for col in columns:
        if col in df.columns:
            df = df.with_columns(
                pl.col(col).str.strip_chars().alias(col)
            )
    return df


def convert_to_numeric(
    df: pl.DataFrame,
    columns: List[str],
    params: Dict[str, Any]
) -> pl.DataFrame:
    """Convert string columns to numeric, removing currency symbols"""
    
    remove_chars = params.get("remove_chars", "$,")
    errors = params.get("errors", "null")
    
    for col in columns:
        if col in df.columns:
            # Remove specified characters
            cleaned = pl.col(col).str.replace_all(f"[{remove_chars}]", "")
            
            # Try to convert to float
            df = df.with_columns(
                cleaned.cast(pl.Float64, strict=False).alias(col)
            )
    
    return df


def unify_date_format(
    df: pl.DataFrame,
    columns: List[str],
    params: Dict[str, Any]
) -> pl.DataFrame:
    """
    Attempt to parse dates and standardize format
    
    Try multiple date formats automatically
    """
    
    target_format = params.get("target_format", "%Y-%m-%d")
    
    for col in columns:
        if col in df.columns:
            try:
                # Try to infer date format
                df = df.with_columns(
                    pl.col(col).str.strptime(
                        pl.Date,
                        format="%d/%m/%Y",
                        strict=False
                    ).or_else(
                        pl.col(col).str.strptime(
                            pl.Date,
                            format="%Y-%m-%d",
                            strict=False
                        )
                    ).or_else(
                        pl.col(col).str.strptime(
                            pl.Date,
                            format="%m/%d/%Y",
                            strict=False
                        )
                    ).alias(col)
                )
            except Exception:
                # If parsing fails, leave as is
                pass
    
    return df


def impute_missing(
    df: pl.DataFrame,
    columns: List[str],
    params: Dict[str, Any]
) -> pl.DataFrame:
    """Impute missing values using specified strategy"""
    
    strategy = params.get("strategy", "forward_fill")
    
    for col in columns:
        if col in df.columns:
            if strategy == "median":
                median_val = df[col].median()
                df = df.with_columns(
                    pl.col(col).fill_null(median_val).alias(col)
                )
            
            elif strategy == "mean":
                mean_val = df[col].mean()
                df = df.with_columns(
                    pl.col(col).fill_null(mean_val).alias(col)
                )
            
            elif strategy == "forward_fill":
                df = df.with_columns(
                    pl.col(col).forward_fill().alias(col)
                )
            
            elif strategy == "backward_fill":
                df = df.with_columns(
                    pl.col(col).backward_fill().alias(col)
                )
            
            elif strategy == "constant":
                constant_val = params.get("value", 0)
                df = df.with_columns(
                    pl.col(col).fill_null(constant_val).alias(col)
                )
    
    return df


def remove_duplicates(df: pl.DataFrame) -> pl.DataFrame:
    """Remove exact duplicate rows"""
    return df.unique()


def rename_columns(df: pl.DataFrame, column_mapping: Dict[str, str]) -> pl.DataFrame:
    """Rename columns according to mapping"""
    rename_dict = {
        orig: new
        for orig, new in column_mapping.items()
        if orig in df.columns
    }
    return df.rename(rename_dict)


def save_to_parquet(df: pl.DataFrame, output_dir: str) -> Optional[str]:
    """
    Save dataframe to Parquet format
    
    Returns:
        Path to saved parquet file, or None if failed
    """
    try:
        # Create output directory if it doesn't exist
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        # Generate filename with timestamp
        from datetime import datetime
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        output_filename = f"data_v1_{timestamp}.parquet"
        output_path = os.path.join(output_dir, output_filename)
        
        # Save to parquet
        df.write_parquet(output_path)
        
        return output_path
    
    except Exception as e:
        print(f"Error saving to Parquet: {e}")
        return None
