# IssueLens

FastAPI and Google Gemini web app for GitHub issue triage, file localization, action planning, and test command suggestions.

## Tech Stack
- Backend: FastAPI, Uvicorn, LangChain Google GenAI, GitHub REST API
- Frontend: Tailwind CSS, Vanilla JavaScript (`static/index.html`)

## Local Setup
1. Create and activate virtual environment:
   - `python -m venv .venv`
   - `.\.venv\Scripts\Activate.ps1`
2. Install dependencies: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and add your keys.
4. Start server: `uvicorn api:app --reload`
5. Open `http://127.0.0.1:8000`
