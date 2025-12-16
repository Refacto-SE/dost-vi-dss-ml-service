# Machine Learning Service

## Getting Started

### 1. Install dependencies

Make sure you have [Poetry](https://python-poetry.org/) installed. If not, install it:

```bash
curl -sSL https://install.python-poetry.org | python3 -
```

Then install the project dependencies:

```bash
poetry install --no-root
```

#### Development dependencies only:

Development dependencies (pytest, ruff, pre-commit) are automatically included with `poetry install`.

### 2. Set up pre-commit hooks

```bash
poetry run pre-commit install
```

This enables automated code quality checks before each commit.

### 3. Run the service

create env file

```bash
ML_SERVICE_AUTH_KEY=yourkey
```

```bash
poetry run uvicorn app.main:app --reload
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
docker run --env-file .env -p 8000:8000 dost-vi-dss-ml-service
```

- This maps **container port 8000** to **0.0.0.0:8000**
- The ML service should now be reachable at [http://0.0.0.0:8000](http://0.0.0.0:8000) or [http://localhost:8000](http://localhost:8000)
- Open browser: `http://127.0.0.1:8000/` → Should show `{"message": "Service is alive!"}`

## Development

### Run tests

```bash
poetry run pytest
```

### Code formatting & linting

```bash
poetry run ruff check .          # Check for issues
poetry run ruff check . --fix    # Auto-fix issues
poetry run ruff format .         # Format code
```

## Poetry Commands Reference

| Command                            | Description                                       |
| ---------------------------------- | ------------------------------------------------- |
| `poetry install`                   | Install all dependencies from `poetry.lock`       |
| `poetry add <package>`             | Add a new dependency to the project               |
| `poetry add --group dev <package>` | Add a development dependency                      |
| `poetry remove <package>`          | Remove a dependency from the project              |
| `poetry update`                    | Update all dependencies to their latest versions  |
| `poetry update <package>`          | Update a specific package                         |
| `poetry show`                      | List all installed packages                       |
| `poetry show <package>`            | Show details about a specific package             |
| `poetry run <command>`             | Run a command within the virtual environment      |
| `poetry shell`                     | Activate the virtual environment shell            |
| `poetry lock`                      | Update `poetry.lock` without installing packages  |
| `poetry env info`                  | Display information about the virtual environment |
