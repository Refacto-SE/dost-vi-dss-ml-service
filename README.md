# Machine Learning Service

## Getting Started

### 1. Set up a virtual environment (optional)

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
.\venv\Scripts\Activate.ps1 # Windows PowerShell
```

### 2. Install dependencies

```bash
pip install -e .
```

### 3. Run the service locally

#### Development dependencies (includes pytest, ruff):

```bash
pip install -e ".[dev]"
```

### 3. Set up pre-commit hooks (optional)

```bash
pre-commit install
```

This enables automated code quality checks before each commit.

### 4. Run the service

```bash
uvicorn app.main:app --reload
```

- Open browser: [http://127.0.0.1:8000/](http://127.0.0.1:8000/) → Should show `{"message": "Service is alive!"}`

---

## Running with Docker

We provide a Docker setup to run the ML service in a containerized environment. This ensures consistency across all machines and matches the production environment.

> **Note:** Docker must be installed on your machine to run the following commands.
> You can download Docker Desktop here: [https://www.docker.com/get-started](https://www.docker.com/get-started)

### **1. Build the Docker image**

Run this in the root of the ML service repo:

```bash
docker build -t dost-vi-dss-ml-service .
```

This will create a Docker image named `dost-vi-dss-ml-service`.

---

### **2. Run the Docker container**

After building the image, start a container:

```bash
docker run -p 8000:8000 dost-vi-dss-ml-service
```

- This maps **container port 8000** to **0.0.0.0:8000**
- The ML service should now be reachable at [http://0.0.0.0:8000](http://0.0.0.0:8000) or [http://localhost:8000](http://localhost:8000)
- Open browser: `http://127.0.0.1:8000/` → Should show `{"message": "Service is alive!"}`

## Development

### Run tests

```bash
pytest
```

### Code formatting & linting

```bash
ruff check .          # Check for issues
ruff check . --fix    # Auto-fix issues
ruff format .         # Format code
```
