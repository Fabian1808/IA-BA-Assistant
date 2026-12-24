"""Pruebas unitarias del perfilador, planificador y ejecutor ETL."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT))

from data_profiler import profile_data  # noqa: E402
from etl_core import execute_etl_plan, execute_step, load_data  # noqa: E402
from etl_planner import generate_etl_plan, parse_etl_plan  # noqa: E402
from generate_example_data import generate_sample_csv  # noqa: E402


def test_perfil_plan_y_ejecucion(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    csv_file = generate_sample_csv("ventas.csv", rows=200)
    profile = profile_data(csv_file, sample_size=200)
    assert "error" not in profile
    assert profile["column_count"] == 6
    assert profile["sampled_rows"] == 200

    plan = generate_etl_plan(profile, plan_name="Limpieza")
    assert parse_etl_plan(plan)["valid"] is True
    assert plan["column_mapping"]["Monto"] == "total_amount"
    actions = {step["action"] for step in plan["steps"]}
    assert {"trim_whitespace", "convert_to_numeric", "unify_date_format",
            "remove_duplicates", "rename_columns"} <= actions
    assert plan["column_mapping"]["Fecha Pedido"] == "order_date"
    assert len(set(plan["column_mapping"].values())) == len(plan["column_mapping"])

    # Un archivo con >5 % de nulos debe generar un paso de imputación.
    profile_con_nulos = {
        "column_names_original": ["Monto", "Region"],
        "column_types_inferred": {"Monto": "Float64", "Region": "String"},
        "missing_values_pct": {"Monto": 20.0, "Region": 0.0},
        "potential_errors_detected": [],
        "language_detected": {},
        "column_count": 2,
        "sampled_rows": 100,
    }
    plan_nulos = generate_etl_plan(profile_con_nulos)
    assert any(step["action"] == "impute_missing" for step in plan_nulos["steps"])

    result = execute_etl_plan(csv_file, plan, str(tmp_path / "out"))
    assert result["success"] is True
    assert result["statistics"]["original_rows"] == 200
    assert result["statistics"]["final_columns"] == 6
    assert Path(result["output_parquet_path"]).exists()


def test_paso_desconocido_reporta_error(tmp_path):
    csv_file = tmp_path / "simple.csv"
    csv_file.write_text("a,b\n1,2\n", encoding="utf-8")
    df = load_data(str(csv_file))
    assert df is not None
    outcome = execute_step(df, {"action": "accion_inexistente"})
    assert "error" in outcome
    result = execute_etl_plan(
        str(csv_file),
        {
            "pipeline_name": "Malo",
            "version": 1,
            "column_mapping": {},
            "steps": [{"action": "accion_inexistente"}],
        },
        str(tmp_path / "out"),
    )
    assert result["success"] is False
    assert "accion_inexistente" in result["error"]


def test_parse_etl_plan_rechaza_campos_faltantes():
    assert "error" in parse_etl_plan({"pipeline_name": "x"})
    assert parse_etl_plan(
        {
            "pipeline_name": "x",
            "version": 1,
            "column_mapping": {},
            "steps": [],
        }
    )["valid"] is True
