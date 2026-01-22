# Intelligent Data Stories

## Setup (Windows PowerShell)
# from project root
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install backend deps
cd backend
pip install -r requirements.txt

# Install frontend deps
cd ../frontend
pip install -r requirements.txt

# Run backend (new terminal)
cd backend
uvicorn app.main:app --reload --port 8000

# Run frontend (another terminal)
cd frontend
streamlit run streamlit_app.py --server.port 8501
