"""
Setup Script - Initialize AI-BA Assistant Environment
Creates directories, generates example data, and provides setup instructions
"""
import os
import subprocess
import sys
from pathlib import Path


def create_directories():
    """Create necessary project directories"""
    
    dirs = [
        "backend/uploads",
        "backend/processed_data",
        "frontend",
        "logs"
    ]
    
    for dir_path in dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created: {dir_path}")


def create_env_file():
    """Create .env file from template if doesn't exist"""
    
    if os.path.exists(".env"):
        print("⚠️  .env file already exists")
        return
    
    env_content = """# AI-BA Assistant Configuration

# Backend
DATABASE_URL=postgresql://postgres:password@localhost:5432/ai_ba_db
SECRET_KEY=your-super-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Server
BACKEND_HOST=127.0.0.1
BACKEND_PORT=8000
BACKEND_URL=http://127.0.0.1:8000

# Streamlit
STREAMLIT_SERVER_PORT=8501

# File Storage
UPLOAD_FOLDER=backend/uploads
PROCESSED_DATA_FOLDER=backend/processed_data
"""
    
    with open(".env", "w") as f:
        f.write(env_content)
    
    print("✅ Created .env file")


def install_dependencies():
    """Install Python dependencies"""
    
    print("\n📦 Installing dependencies...")
    print("   This may take a few minutes...")
    
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ])
        print("✅ Dependencies installed")
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        print("   Run: pip install -r requirements.txt")


def generate_example_data():
    """Generate example data for testing"""
    
    print("\n📊 Generating example data...")
    
    try:
        from generate_example_data import generate_sample_csv
        csv_file = generate_sample_csv()
        print(f"✅ Example data created: {csv_file}")
    except Exception as e:
        print(f"⚠️  Could not generate example data: {e}")


def print_setup_instructions():
    """Print setup instructions"""
    
    instructions = """
╔════════════════════════════════════════════════════════════════╗
║         AI BUSINESS ANALYST ASSISTANT - SETUP COMPLETE         ║
╚════════════════════════════════════════════════════════════════╝

📋 NEXT STEPS:

1️⃣  DATABASE SETUP
   - Install PostgreSQL if not already installed
   - Create database: createdb ai_ba_db
   - Or use connection string in .env:
     postgres://user:password@localhost:5432/ai_ba_db

2️⃣  INITIALIZE DATABASE
   cd backend
   python init_db.py

3️⃣  START BACKEND SERVER (Terminal 1)
   cd backend
   python main.py
   
   Or with uvicorn:
   uvicorn main:app --reload --host 127.0.0.1 --port 8000
   
   📚 API Docs: http://localhost:8000/docs

4️⃣  START FRONTEND (Terminal 2)
   streamlit run frontend/app.py
   
   🌐 UI: http://localhost:8501

5️⃣  TEST THE SYSTEM
   python test_integration.py
   
   This will:
   - Generate sample sales data
   - Profile the data
   - Generate ETL plan
   - Execute transformations
   - Test analysis features

═══════════════════════════════════════════════════════════════════

📚 USAGE FLOW:

Fase 1 - ETL:
  1. Register/Login
  2. Create Project
  3. Upload CSV/Excel file
  4. Review auto-generated ETL plan
  5. (Optional) Correct plan based on your business logic
  6. Execute plan → Get cleaned data in Parquet

Fase 2 - Analysis:
  1. Use processed data for:
     - Dynamic dashboard generation (prompts → queries)
     - RAG-based Q&A (grounded responses with feedback)

═══════════════════════════════════════════════════════════════════

🔑 KEY FEATURES:

✓ Multi-tenant (user isolation via user_id)
✓ JWT authentication
✓ Ultra-fast Polars processing
✓ Parquet storage
✓ RLHF feedback loops for:
  - ETL plan improvement
  - Analysis response refinement
✓ Language detection
✓ Automatic data quality assessment
✓ Semantic column mapping

═══════════════════════════════════════════════════════════════════

📖 DOCUMENTATION:

See README.md for:
  - Architecture overview
  - API endpoints
  - Database schema
  - Configuration

═══════════════════════════════════════════════════════════════════

💡 TROUBLESHOOTING:

If database connection fails:
  - Verify PostgreSQL is running
  - Check DATABASE_URL in .env
  - Ensure database ai_ba_db exists

If Polars import fails:
  - pip install polars

If Streamlit fails to connect:
  - Ensure backend is running on http://127.0.0.1:8000
  - Check BACKEND_URL in .env

═══════════════════════════════════════════════════════════════════

🚀 Let's Go!

"""
    
    print(instructions)


def main():
    """Main setup flow"""
    
    print("\n" + "="*60)
    print("🚀 AI-BA Assistant - Setup")
    print("="*60)
    
    create_directories()
    create_env_file()
    
    print("\n⚙️  Setup completed!")
    print_setup_instructions()


if __name__ == "__main__":
    main()
