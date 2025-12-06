

# Machine Learning Service

## Getting Started

### 1. Set up a virtual environment

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
.\venv\Scripts\Activate.ps1 # Windows PowerShell
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the service

```bash
uvicorn app.main:app --reload
```

* Open browser: `http://127.0.0.1:8000/` → Should show `{"message": "Service is alive!"}`
