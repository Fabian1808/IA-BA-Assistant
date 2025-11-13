"""
Streamlit Frontend - AI-BA Assistant
Multi-tenant UI for ETL and Analysis
"""
import streamlit as st
import requests
import json
import os
from typing import Optional, Dict, List, Any
from datetime import datetime

# Configuration
BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")

# Page config
st.set_page_config(
    page_title="AI Business Analyst Assistant",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        padding: 10px;
        border-radius: 5px;
    }
    .error-box {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        padding: 10px;
        border-radius: 5px;
    }
    .info-box {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        padding: 10px;
        border-radius: 5px;
    }
    </style>
""", unsafe_allow_html=True)


# ==================== SESSION STATE MANAGEMENT ====================

def init_session_state():
    """Initialize session state variables"""
    if "token" not in st.session_state:
        st.session_state.token = None
    if "user_id" not in st.session_state:
        st.session_state.user_id = None
    if "username" not in st.session_state:
        st.session_state.username = None
    if "current_project_id" not in st.session_state:
        st.session_state.current_project_id = None
    if "current_file_id" not in st.session_state:
        st.session_state.current_file_id = None
    if "etl_plan" not in st.session_state:
        st.session_state.etl_plan = None
    if "processed_data_path" not in st.session_state:
        st.session_state.processed_data_path = None


init_session_state()


# ==================== HELPER FUNCTIONS ====================

def get_headers() -> Dict[str, str]:
    """Get request headers with JWT token"""
    if st.session_state.token:
        return {
            "Authorization": f"Bearer {st.session_state.token}",
            "Content-Type": "application/json"
        }
    return {"Content-Type": "application/json"}


def api_request(method: str, endpoint: str, **kwargs) -> Optional[Dict]:
    """Make authenticated API request"""
    try:
        url = f"{BACKEND_URL}{endpoint}"
        headers = get_headers()
        
        if method.upper() == "GET":
            response = requests.get(url, headers=headers, **kwargs)
        elif method.upper() == "POST":
            response = requests.post(url, headers=headers, **kwargs)
        elif method.upper() == "PUT":
            response = requests.put(url, headers=headers, **kwargs)
        else:
            return None
        
        if response.status_code in [200, 201]:
            return response.json()
        else:
            st.error(f"API Error: {response.status_code} - {response.text}")
            return None
    
    except Exception as e:
        st.error(f"Request failed: {str(e)}")
        return None


# ==================== AUTHENTICATION PAGE ====================

def page_auth():
    """Authentication page - Register and Login"""
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("# 🔐 AI Business Analyst Assistant")
        st.markdown("---")
        
        tab1, tab2 = st.tabs(["📝 Registrarse", "🔓 Iniciar Sesión"])
        
        with tab1:
            st.subheader("Crear Nueva Cuenta")
            
            with st.form("register_form"):
                username = st.text_input("Usuario", placeholder="tu_usuario")
                email = st.text_input("Email", placeholder="tu@email.com")
                full_name = st.text_input("Nombre Completo (opcional)")
                password = st.text_input("Contraseña", type="password")
                password_confirm = st.text_input("Confirmar Contraseña", type="password")
                
                submitted = st.form_submit_button("📝 Registrarse", use_container_width=True)
                
                if submitted:
                    if password != password_confirm:
                        st.error("Las contraseñas no coinciden")
                    elif len(password) < 6:
                        st.error("La contraseña debe tener al menos 6 caracteres")
                    else:
                        result = api_request("POST", "/register", json={
                            "username": username,
                            "email": email,
                            "password": password,
                            "full_name": full_name
                        })
                        
                        if result:
                            st.session_state.token = result["access_token"]
                            st.session_state.user_id = result["user_id"]
                            st.session_state.username = username
                            st.success("✅ Cuenta creada. Redirigiendo...")
                            st.rerun()
        
        with tab2:
            st.subheader("Iniciar Sesión")
            
            with st.form("login_form"):
                username = st.text_input("Usuario")
                password = st.text_input("Contraseña", type="password")
                
                submitted = st.form_submit_button("🔓 Iniciar Sesión", use_container_width=True)
                
                if submitted:
                    result = api_request("POST", "/login", json={
                        "username": username,
                        "password": password
                    })
                    
                    if result:
                        st.session_state.token = result["access_token"]
                        st.session_state.user_id = result["user_id"]
                        st.session_state.username = username
                        st.success("✅ Sesión iniciada. Redirigiendo...")
                        st.rerun()


# ==================== MAIN APP PAGE ====================

def page_main():
    """Main application page"""
    
    # Sidebar
    with st.sidebar:
        st.markdown(f"### 👤 {st.session_state.username}")
        
        if st.button("🚪 Cerrar Sesión", use_container_width=True):
            st.session_state.token = None
            st.session_state.user_id = None
            st.session_state.username = None
            st.rerun()
        
        st.markdown("---")
        
        # Project selector
        st.subheader("📁 Proyectos")
        
        projects = api_request("GET", "/projects")
        if projects:
            project_names = {p["id"]: p["project_name"] for p in projects}
            selected_project = st.selectbox(
                "Selecciona un proyecto",
                options=list(project_names.keys()),
                format_func=lambda x: project_names[x]
            )
            st.session_state.current_project_id = selected_project
        
        if st.button("➕ Nuevo Proyecto", use_container_width=True):
            st.session_state.show_new_project_dialog = True
    
    # Main content
    st.markdown("# 📊 AI Business Analyst Assistant - Fase 1 ETL")
    
    # Tabs for different views
    tab1, tab2, tab3 = st.tabs(["📤 Cargar Datos", "🔧 Planes ETL", "📈 Análisis"])
    
    with tab1:
        page_upload_data()
    
    with tab2:
        page_etl_plans()
    
    with tab3:
        page_analysis()


# ==================== TAB 1: UPLOAD DATA ====================

def page_upload_data():
    """Data upload interface"""
    
    if not st.session_state.current_project_id:
        st.warning("⚠️ Selecciona un proyecto primero")
        return
    
    st.subheader("📤 Cargar Archivo de Datos")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.info("📌 Soportados: CSV, Excel (.xlsx, .xls)")
        
        uploaded_file = st.file_uploader(
            "Arrastra tu archivo aquí o haz clic para seleccionar",
            type=["csv", "xlsx", "xls"],
            key=f"file_uploader_{st.session_state.current_project_id}"
        )
        
        if uploaded_file and st.button("📤 Subir Archivo", use_container_width=True):
            with st.spinner("Analizando archivo..."):
                # Upload file
                files = {"file": (uploaded_file.name, uploaded_file, "application/octet-stream")}
                
                result = api_request(
                    "POST",
                    f"/upload_file?project_id={st.session_state.current_project_id}",
                    files=files
                )
                
                if result and result.get("upload_status") == "success":
                    st.session_state.current_file_id = result["file_id"]
                    
                    # Display profile
                    st.success("✅ Archivo subido y analizado")
                    
                    profile = result.get("profile", {})
                    
                    # Display profile information
                    with st.expander("📋 Perfil de Datos", expanded=True):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.metric(
                                "Columnas",
                                profile.get("column_count", 0)
                            )
                            st.metric(
                                "Filas Analizadas",
                                profile.get("sampled_rows", 0)
                            )
                        
                        with col2:
                            st.markdown("**Tipos de Datos Detectados:**")
                            for col, dtype in profile.get("column_types_inferred", {}).items():
                                st.text(f"  {col}: {dtype}")
                        
                        # Missing values
                        st.markdown("**Valores Faltantes (%):**")
                        missing = profile.get("missing_values_pct", {})
                        for col, pct in missing.items():
                            st.text(f"  {col}: {pct}%")
                        
                        # Errors detected
                        if profile.get("potential_errors_detected"):
                            st.warning("⚠️ **Errores Detectados:**")
                            for error in profile["potential_errors_detected"]:
                                st.text(f"  • {error}")
                    
                    # Button to generate ETL plan
                    st.markdown("---")
                    if st.button("🔧 Generar Plan ETL", use_container_width=True, key="gen_etl_plan"):
                        with st.spinner("Generando plan de limpieza..."):
                            plan_result = api_request(
                                "POST",
                                f"/etl_plan/generate?file_id={st.session_state.current_file_id}&plan_name=Auto_Limpieza"
                            )
                            
                            if plan_result:
                                st.session_state.etl_plan = plan_result.get("plan")
                                st.success("✅ Plan generado")
                                st.rerun()


# ==================== TAB 2: ETL PLANS ====================

def page_etl_plans():
    """ETL plan management and execution"""
    
    if not st.session_state.current_project_id:
        st.warning("⚠️ Selecciona un proyecto primero")
        return
    
    st.subheader("🔧 Planes de Transformación ETL")
    
    if st.session_state.etl_plan:
        plan = st.session_state.etl_plan
        
        st.info("💡 **Plan Generado Automáticamente**")
        
        # Display plan details
        with st.expander("📋 Detalles del Plan", expanded=True):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Mapeo de Columnas:**")
                mapping = plan.get("column_mapping", {})
                for orig, new in mapping.items():
                    st.text(f"  {orig} → {new}")
            
            with col2:
                st.markdown("**Pasos de Transformación:**")
                for i, step in enumerate(plan.get("steps", []), 1):
                    action = step.get("action", "unknown")
                    desc = step.get("description", "")
                    st.text(f"  {i}. {action}: {desc}")
        
        # User feedback section
        st.markdown("---")
        st.subheader("✏️ Corregir Plan (RLHF)")
        
        st.info(
            "🎯 Si deseas modificar el plan, edita el JSON a continuación. "
            "El plan actualizado se usará para futuros archivos similares."
        )
        
        plan_json_text = st.text_area(
            "Edita el plan JSON:",
            value=json.dumps(plan, indent=2),
            height=300,
            key="plan_editor"
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("💾 Guardar Plan Corregido", use_container_width=True):
                try:
                    updated_plan = json.loads(plan_json_text)
                    
                    # Save updated plan
                    result = api_request(
                        "PUT",
                        f"/etl_plan/{st.session_state.current_file_id}",
                        json=updated_plan
                    )
                    
                    if result:
                        st.success("✅ Plan actualizado y guardado como versión activa")
                except json.JSONDecodeError:
                    st.error("❌ JSON inválido")
        
        with col2:
            if st.button("▶️ Ejecutar Plan", use_container_width=True):
                with st.spinner("Ejecutando transformaciones..."):
                    # Execute plan
                    result = api_request(
                        "POST",
                        f"/etl_plan/{st.session_state.current_file_id}/execute"
                    )
                    
                    if result and result.get("success"):
                        st.session_state.processed_data_path = result["output_parquet_path"]
                        
                        st.success("✅ Plan ejecutado exitosamente")
                        
                        # Display statistics
                        stats = result.get("statistics", {})
                        col1, col2, col3 = st.columns(3)
                        col1.metric("Filas Originales", stats.get("original_rows", 0))
                        col2.metric("Filas Finales", stats.get("final_rows", 0))
                        col3.metric("Filas Removidas", stats.get("rows_removed", 0))
                        
                        # Display execution log
                        with st.expander("📋 Log de Ejecución"):
                            for entry in result.get("execution_log", []):
                                st.text(f"✓ {entry['action']}: {entry['description']}")
    else:
        st.info("⚠️ Carga un archivo primero para generar un plan")


# ==================== TAB 3: ANALYSIS ====================

def page_analysis():
    """Analysis interface (Fase 2)"""
    
    if not st.session_state.processed_data_path:
        st.info("⚠️ Necesitas procesar datos primero (Fase 1: ETL)")
        return
    
    st.subheader("📈 Análisis Interactivo (Fase 2)")
    
    st.info(
        "💬 Escribe una pregunta y el sistema generará un dashboard dinámico. "
        "Ejemplos: 'Muéstrame ventas por región', 'Top 5 productos'"
    )
    
    prompt = st.text_area(
        "¿Qué quieres analizar?",
        placeholder="ej: Muéstrame las ventas totales por región...",
        height=100
    )
    
    if st.button("📊 Generar Análisis", use_container_width=True):
        if prompt:
            with st.spinner("Generando análisis..."):
                st.info("💡 Fase 2 está en desarrollo. Aquí irá el dashboard dinámico.")
                st.text(f"Prompt: {prompt}")
        else:
            st.warning("⚠️ Escribe una pregunta primero")
    
    st.markdown("---")
    st.subheader("💬 Chat RAG (Respuestas Grounded)")
    
    st.info(
        "💡 Haz preguntas abiertas. El sistema responde con datos reales. "
        "Luego puedes dar feedback (👍/👎) para mejorar respuestas futuras."
    )
    
    question = st.text_area(
        "Tu pregunta:",
        placeholder="ej: ¿Por qué bajaron las ventas en el Norte?",
        height=80
    )
    
    if st.button("🔍 Obtener Respuesta", use_container_width=True):
        if question:
            st.info("💡 RAG Engine en desarrollo...")
            st.text(f"Pregunta: {question}")
        else:
            st.warning("⚠️ Escribe una pregunta primero")


# ==================== MAIN FLOW ====================

def main():
    """Main application flow"""
    
    if not st.session_state.token:
        page_auth()
    else:
        page_main()


if __name__ == "__main__":
    main()
