"""Frontend Streamlit del asistente ETL.

Carga CSV/XLSX, muestra el perfil de calidad, permite revisar el plan de
limpieza generado por reglas y ejecutarlo con Polars.
"""
from __future__ import annotations

import json
import os
from typing import Any, Dict, Optional

import requests
import streamlit as st

BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000").rstrip("/")

st.set_page_config(
    page_title="Asistente ETL de Datos",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


def init_session_state() -> None:
    defaults = {
        "token": None,
        "user_id": None,
        "username": None,
        "project_id": None,
        "file_id": None,
        "profile": None,
        "plan_id": None,
        "plan": None,
        "last_execution": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


init_session_state()


def auth_headers() -> Dict[str, str]:
    headers = {"Content-Type": "application/json"}
    if st.session_state.token:
        headers["Authorization"] = f"Bearer {st.session_state.token}"
    return headers


def api_request(method: str, endpoint: str, **kwargs) -> Optional[Dict[str, Any]]:
    """Llama al backend y muestra errores legibles."""
    headers = auth_headers()
    if "files" in kwargs:
        headers.pop("Content-Type", None)
    headers.update(kwargs.pop("headers", {}))
    try:
        response = requests.request(
            method.upper(),
            f"{BACKEND_URL}{endpoint}",
            headers=headers,
            timeout=120,
            **kwargs,
        )
    except requests.RequestException as exc:
        st.error(f"No se pudo conectar con el backend: {exc}")
        return None

    if response.status_code in (200, 201):
        return response.json()
    try:
        detail = response.json().get("detail", response.text)
    except ValueError:
        detail = response.text
    st.error(f"Error {response.status_code}: {detail}")
    return None


def page_auth() -> None:
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("# 📊 Asistente ETL de Datos")
        st.caption("Perfilado, planificación y ejecución de limpieza con reglas y Polars")
        st.markdown("---")
        tab_register, tab_login = st.tabs(["Registrarse", "Iniciar sesión"])

        with tab_register:
            with st.form("register_form"):
                username = st.text_input("Usuario", placeholder="analista")
                email = st.text_input("Email", placeholder="analista@empresa.com")
                full_name = st.text_input("Nombre completo (opcional)")
                password = st.text_input("Contraseña (mínimo 8 caracteres)", type="password")
                password_confirm = st.text_input("Confirmar contraseña", type="password")
                submitted = st.form_submit_button("Crear cuenta", use_container_width=True)
            if submitted:
                if password != password_confirm:
                    st.error("Las contraseñas no coinciden")
                elif len(password) < 8:
                    st.error("La contraseña debe tener al menos 8 caracteres")
                else:
                    result = api_request(
                        "POST",
                        "/register",
                        json={
                            "username": username,
                            "email": email,
                            "password": password,
                            "full_name": full_name or None,
                        },
                    )
                    if result:
                        st.session_state.token = result["access_token"]
                        st.session_state.user_id = result["user_id"]
                        st.session_state.username = username
                        st.rerun()

        with tab_login:
            with st.form("login_form"):
                username = st.text_input("Usuario")
                password = st.text_input("Contraseña", type="password")
                submitted = st.form_submit_button("Iniciar sesión", use_container_width=True)
            if submitted:
                result = api_request(
                    "POST", "/login", json={"username": username, "password": password}
                )
                if result:
                    st.session_state.token = result["access_token"]
                    st.session_state.user_id = result["user_id"]
                    st.session_state.username = username
                    st.rerun()


def sidebar() -> None:
    with st.sidebar:
        st.markdown(f"### 👤 {st.session_state.username}")
        if st.button("Cerrar sesión", use_container_width=True):
            for key in (
                "token",
                "user_id",
                "username",
                "project_id",
                "file_id",
                "profile",
                "plan_id",
                "plan",
                "last_execution",
            ):
                st.session_state[key] = None
            st.rerun()

        st.markdown("---")
        st.subheader("Proyectos")
        projects = api_request("GET", "/projects") or []
        if projects:
            names = {p["id"]: p["project_name"] for p in projects}
            ids = list(names.keys())
            current = st.session_state.project_id
            index = ids.index(current) if current in ids else 0
            selected = st.selectbox(
                "Selecciona un proyecto",
                options=ids,
                index=index,
                format_func=lambda project_id: names[project_id],
            )
            if selected != st.session_state.project_id:
                st.session_state.project_id = selected
                st.session_state.file_id = None
                st.session_state.profile = None
                st.session_state.plan_id = None
                st.session_state.plan = None
                st.session_state.last_execution = None
                st.rerun()
        else:
            st.caption("Aún no tienes proyectos.")

        with st.expander("➕ Nuevo proyecto"):
            with st.form("new_project_form"):
                project_name = st.text_input("Nombre")
                description = st.text_input("Descripción (opcional)")
                create = st.form_submit_button("Crear proyecto", use_container_width=True)
            if create:
                if not project_name.strip():
                    st.warning("Escribe un nombre para el proyecto")
                else:
                    created = api_request(
                        "POST",
                        "/projects",
                        json={
                            "project_name": project_name.strip(),
                            "description": description or None,
                        },
                    )
                    if created:
                        st.session_state.project_id = created["id"]
                        st.success("Proyecto creado")
                        st.rerun()


def render_profile(profile: Dict[str, Any]) -> None:
    with st.expander("Perfil de datos", expanded=True):
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Filas analizadas (muestra)", profile.get("sampled_rows", 0))
            st.metric("Columnas", profile.get("column_count", 0))
        with col2:
            for col, dtype in profile.get("column_types_inferred", {}).items():
                st.text(f"{col}: {dtype}")
        if profile.get("missing_values_pct"):
            st.markdown("**Valores faltantes (%):**")
            for col, pct in profile["missing_values_pct"].items():
                st.text(f"{col}: {pct}%")
        errors = profile.get("potential_errors_detected") or []
        if errors:
            st.warning("Posibles problemas detectados:")
            for error in errors:
                st.text(f"• {error}")


def tab_upload_data() -> None:
    if not st.session_state.project_id:
        st.warning("Selecciona o crea un proyecto en la barra lateral.")
        return

    st.subheader("Cargar archivo")
    st.info("Formatos soportados: CSV y XLSX (máximo 25 MB).")
    uploaded_file = st.file_uploader(
        "Selecciona un archivo",
        type=["csv", "xlsx"],
        key=f"uploader_{st.session_state.project_id}",
    )
    if uploaded_file and st.button("Subir y perfilar", use_container_width=True):
        files = {"file": (uploaded_file.name, uploaded_file, "application/octet-stream")}
        result = api_request(
            "POST",
            f"/upload_file?project_id={st.session_state.project_id}",
            files=files,
        )
        if result and result.get("upload_status") == "success":
            st.session_state.file_id = result["file_id"]
            st.session_state.profile = result.get("profile")
            st.session_state.plan_id = None
            st.session_state.plan = None
            st.session_state.last_execution = None
            st.rerun()

    if st.session_state.profile:
        st.success("Archivo cargado y perfilado.")
        render_profile(st.session_state.profile)
        if st.session_state.file_id:
            if st.button("Generar plan de limpieza", use_container_width=True):
                plan_result = api_request(
                    "POST",
                    f"/etl_plan/generate?file_id={st.session_state.file_id}&plan_name=Auto_Limpieza",
                )
                if plan_result:
                    st.session_state.plan_id = plan_result["plan_id"]
                    st.session_state.plan = plan_result["plan"]
                    st.session_state.last_execution = None
                    st.rerun()


def tab_etl_plans() -> None:
    if not st.session_state.plan_id or not st.session_state.plan:
        st.info("Sube un archivo y genera un plan para verlo aquí.")
        return

    plan = st.session_state.plan
    st.subheader("Plan de limpieza")
    st.caption(
        f"Plan #{st.session_state.plan_id} · generado con reglas deterministas "
        "(no hay modelo de lenguaje involucrado)."
    )

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Mapeo de columnas**")
        for original, target in plan.get("column_mapping", {}).items():
            st.text(f"{original} → {target}")
    with col2:
        st.markdown("**Pasos de transformación**")
        for i, step in enumerate(plan.get("steps", []), 1):
            st.text(f"{i}. {step.get('action')}: {step.get('description', '')}")

    st.markdown("---")
    st.subheader("Revisar y ejecutar")
    plan_text = st.text_area(
        "Edita el plan JSON si lo necesitas",
        value=json.dumps(plan, indent=2, ensure_ascii=False),
        height=280,
    )
    col_save, col_run = st.columns(2)

    with col_save:
        if st.button("Guardar como nueva versión", use_container_width=True):
            try:
                updated_plan = json.loads(plan_text)
            except json.JSONDecodeError as exc:
                st.error(f"JSON inválido: {exc}")
            else:
                result = api_request(
                    "PUT", f"/etl_plan/{st.session_state.plan_id}", json=updated_plan
                )
                if result:
                    st.session_state.plan_id = result["plan_id"]
                    st.session_state.plan = result["plan"]
                    st.success(f"Plan guardado como versión {result.get('new_version')}.")

    with col_run:
        if st.button("Ejecutar plan", use_container_width=True):
            result = api_request(
                "POST", f"/etl_plan/{st.session_state.plan_id}/execute"
            )
            if result and result.get("success"):
                st.session_state.last_execution = result
                st.rerun()

    execution = st.session_state.last_execution
    if execution:
        st.success("Plan ejecutado correctamente.")
        stats = execution.get("statistics", {})
        c1, c2, c3 = st.columns(3)
        c1.metric("Filas originales", stats.get("original_rows", 0))
        c2.metric("Filas finales", stats.get("final_rows", 0))
        c3.metric("Filas eliminadas", stats.get("rows_removed", 0))
        st.caption(f"Parquet generado: {execution.get('output_parquet_path')}")
        with st.expander("Log de ejecución"):
            for entry in execution.get("execution_log", []):
                st.text(
                    f"✓ {entry.get('action')}: {entry.get('description', '')} "
                    f"({entry.get('rows_after')} filas)"
                )


def page_main() -> None:
    sidebar()
    st.markdown("# 📊 Asistente ETL de Datos")
    tab_upload, tab_plans = st.tabs(["Cargar datos", "Plan ETL"])
    with tab_upload:
        tab_upload_data()
    with tab_plans:
        tab_etl_plans()


def main() -> None:
    if not st.session_state.token:
        page_auth()
    else:
        page_main()


if __name__ == "__main__":
    main()
