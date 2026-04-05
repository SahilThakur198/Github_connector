# 🔌 GitHub Cloud Connector

A lightweight REST API that integrates with the **GitHub API**, built with **Python** and **FastAPI**. It authenticates via a Personal Access Token (PAT), and exposes clean endpoints to interact with GitHub repositories, issues, commits, and pull requests.

---

## ✨ Features

| Feature               | Endpoint               | Method |
| --------------------- | ---------------------- | ------ |
| Health Check          | `/api/health`          | GET    |
| List Repositories     | `/api/repos`           | GET    |
| Create Issue          | `/api/create-issue`    | POST   |
| List Issues           | `/api/list-issues`     | GET    |
| Fetch Commits         | `/api/commits`         | GET    |
| Create Pull Request   | `/api/create-pull-request` | POST |

- **Secure Authentication** — GitHub PAT loaded from environment variables (never hardcoded)
- **Full Error Handling** — GitHub API errors are caught and returned with proper HTTP status codes
- **Auto-generated Docs** — Interactive Swagger UI at `/docs` and ReDoc at `/redoc`
- **Async** — Non-blocking HTTP calls via `httpx`
- **Typed & Validated** — Pydantic models for request/response validation

---

## 📁 Project Structure

```
github-connector/
├── app/
│   ├── __init__.py          # Package marker
│   ├── config.py            # Settings loaded from .env
│   ├── github_client.py     # GitHub API client (async, httpx)
│   ├── routes.py            # FastAPI route handlers
│   ├── schemas.py           # Pydantic request/response models
│   └── main.py              # FastAPI app entry point
├── tests/
│   └── test_routes.py       # Unit tests
├── .env.example             # Template for environment variables
├── .gitignore               # Git ignore rules
├── requirements.txt         # Python dependencies
├── run.py                   # Convenience start script
└── README.md                # This file
```

---

## 🚀 Setup Instructions

### Prerequisites

- **Python 3.10+**
- A **GitHub Personal Access Token** ([create one here](https://github.com/settings/tokens))
  - Required scopes: `repo`, `read:user`

### 1. Clone the Repository

```bash
git clone https://github.com/<your-username>/github-connector.git
cd github-connector
```

### 2. Create a Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

```bash
# Copy the example and fill in your token
cp .env.example .env
```

Edit `.env` and replace the placeholder with your real GitHub PAT:

```
GITHUB_TOKEN=ghp_your_real_token_here
```

> ⚠️ **Never commit your `.env` file.** It is already in `.gitignore`.

### 5. Run the Server

```bash
python run.py
```

Or use uvicorn directly:

```bash
uvicorn app.main:app --reload
```

The server starts at **http://localhost:8000**.

---

## 📖 API Endpoints

### `GET /` — Root

Returns a welcome message with links to documentation.

---

### `GET /api/health` — Health Check

Validates the GitHub token and returns the authenticated username.

**Response:**
```json
{
  "status": "healthy",
  "github_user": "your-username",
  "message": "GitHub Cloud Connector is running."
}
```

---

### `GET /api/repos` — List Repositories

| Parameter  | Type   | Default   | Description                                    |
| ---------- | ------ | --------- | ---------------------------------------------- |
| `username` | string | *(self)*  | GitHub username (omit for authenticated user)   |
| `page`     | int    | 1         | Page number                                    |
| `per_page` | int    | 30        | Results per page (max 100)                     |
| `sort`     | string | updated   | Sort by: `created`, `updated`, `pushed`, `full_name` |

**Example:**
```bash
curl "http://localhost:8000/api/repos?username=octocat&per_page=5"
```

---

### `POST /api/create-issue` — Create Issue

**Request Body:**
```json
{
  "owner": "octocat",
  "repo": "hello-world",
  "title": "Bug: something broke",
  "body": "Detailed description here",
  "labels": ["bug"],
  "assignees": ["octocat"]
}
```

**Example:**
```bash
curl -X POST "http://localhost:8000/api/create-issue" \
  -H "Content-Type: application/json" \
  -d '{"owner": "your-user", "repo": "your-repo", "title": "Test issue"}'
```

---

### `GET /api/list-issues` — List Issues

| Parameter | Type   | Default | Description                          |
| --------- | ------ | ------- | ------------------------------------ |
| `owner`   | string | *required* | Repository owner                  |
| `repo`    | string | *required* | Repository name                   |
| `state`   | string | open    | Filter: `open`, `closed`, `all`      |
| `page`    | int    | 1       | Page number                          |
| `per_page`| int    | 30      | Results per page (max 100)           |

**Example:**
```bash
curl "http://localhost:8000/api/list-issues?owner=octocat&repo=hello-world"
```

---

### `GET /api/commits` — Fetch Commits

| Parameter | Type   | Default     | Description                        |
| --------- | ------ | ----------- | ---------------------------------- |
| `owner`   | string | *required*  | Repository owner                   |
| `repo`    | string | *required*  | Repository name                    |
| `sha`     | string | *(default)* | Branch name or SHA to list from    |
| `page`    | int    | 1           | Page number                        |
| `per_page`| int    | 30          | Results per page (max 100)         |

**Example:**
```bash
curl "http://localhost:8000/api/commits?owner=octocat&repo=hello-world&per_page=5"
```

---

### `POST /api/create-pull-request` — Create Pull Request *(Bonus)*

**Request Body:**
```json
{
  "owner": "octocat",
  "repo": "hello-world",
  "title": "Add new feature",
  "head": "feature-branch",
  "base": "main",
  "body": "This PR adds ..."
}
```

---

## 🧪 Running Tests

```bash
pip install pytest pytest-asyncio
pytest tests/ -v
```

---

## 📚 Interactive Documentation

Once the server is running, visit:

- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

## 🛠 Tech Stack

| Component     | Technology                      |
| ------------- | ------------------------------- |
| Language      | Python 3.10+                    |
| Framework     | FastAPI                         |
| HTTP Client   | httpx (async)                   |
| Validation    | Pydantic v2                     |
| Server        | Uvicorn                         |
| Config        | python-dotenv + pydantic-settings |

---

## 📄 License

MIT
