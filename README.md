# AI-Powered Data Storyteller

Upload a dataset and get insights and a written data story. (Edit this line to describe what yours does.)

## Setup (Windows PowerShell)

```powershell
# from project root
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Install backend deps

```powershell
cd backend
pip install -r requirements.txt
```

### Install frontend deps

```powershell
cd ../frontend
pip install -r requirements.txt
```

### Run backend (new terminal)

```powershell
cd backend
uvicorn app.main:app --reload --port 8000
```

### Run frontend (another terminal)

```powershell
cd frontend
# add your frontend run command here
```
