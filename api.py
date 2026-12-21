from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from src.analyzer import IssueAnalysis, analyze_issue
from src.github_client import fetch_repo_context, parse_issue_url

load_dotenv()

app = FastAPI(title="IssueLens API", version="0.1.0")
app.mount("/static", StaticFiles(directory="static"), name="static")


class AnalyzeRequest(BaseModel):
    issue_url: str = Field(..., min_length=10)


class AnalyzeResponse(BaseModel):
    repo: str
    issue_number: int
    issue_title: str
    analysis: IssueAnalysis


@app.get("/")
def serve_ui() -> FileResponse:
    return FileResponse("static/index.html")


@app.post("/api/analyze", response_model=AnalyzeResponse)
def analyze_github_issue(payload: AnalyzeRequest) -> AnalyzeResponse:
    try:
        owner, repo, issue_number = parse_issue_url(payload.issue_url)
        context = fetch_repo_context(owner, repo, issue_number)
        result = analyze_issue(context)
        return AnalyzeResponse(
            repo=f"{owner}/{repo}",
            issue_number=issue_number,
            issue_title=context["title"],
            analysis=result,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {exc}") from exc