"""Prueba manual del flujo ETL: perfil -> plan -> ejecución.

Para pruebas automatizadas usa ``pytest -q``.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT))

from generate_example_data import generate_sample_csv  # noqa: E402

from data_profiler import profile_data  # noqa: E402
from etl_core import execute_etl_plan  # noqa: E402
from etl_planner import generate_etl_plan  # noqa: E402


def main() -> int:
    csv_file = generate_sample_csv("ejemplo_ventas.csv", rows=100)
    profile = profile_data(csv_file, sample_size=100)
    if "error" in profile:
        print(f"Error al perfilar: {profile['error']}")
        return 1
    plan = generate_etl_plan(profile, plan_name="Prueba_Limpieza")
    result = execute_etl_plan(csv_file, plan, "backend/processed_data/demo")
    if not result.get("success"):
        print(f"Error al ejecutar: {result.get('error')}")
        return 1
    stats = result["statistics"]
    print(f"Perfil: {profile['column_count']} columnas, {profile['sampled_rows']} filas")
    print(f"Plan: {len(plan['steps'])} pasos")
    print(
        f"Ejecución: {stats['original_rows']} -> {stats['final_rows']} filas, "
        f"columnas {stats['original_columns']} -> {stats['final_columns']}"
    )
    print(f"Parquet: {result['output_parquet_path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
