import os
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field

from src.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE


class RelevantFile(BaseModel):
    path: str = Field(description="Exact file path from the repository file tree")
    reason: str = Field(description="Why this file is relevant to the issue")


class IssueAnalysis(BaseModel):
    issue_summary: str = Field(description="Concise 2-3 sentence summary of the issue")
    likely_files: list[RelevantFile] = Field(
        description="Top 3 to 5 relevant files from the repository"
    )
    action_plan: list[str] = Field(
        description="Ordered step-by-step implementation and verification plan"
    )
    suggested_test_cmd: str = Field(
        description="Suggested pytest command to verify the fix"
    )


def analyze_issue(context: dict) -> IssueAnalysis:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise ValueError("GEMINI_API_KEY is missing in environment variables.")

    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=api_key,
        temperature=0.2,
    )

    structured_llm = llm.with_structured_output(IssueAnalysis)

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("user", USER_PROMPT_TEMPLATE),
    ])

    chain = prompt | structured_llm

    labels_str = ", ".join(context["labels"]) if context["labels"] else "None"
    file_tree_str = "\n".join(context["file_paths"])

    return chain.invoke({
        "owner": context["owner"],
        "repo": context["repo"],
        "default_branch": context["default_branch"],
        "issue_number": context["issue_number"],
        "title": context["title"],
        "labels": labels_str,
        "body": context["body"][:6000],
        "file_tree": file_tree_str,
    })