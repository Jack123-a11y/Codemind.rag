from pydantic import BaseModel
from typing import Optional


class RepoRequest(BaseModel):
    repo_url: str
    github_token: Optional[str] = None

class IndexRequest(BaseModel):
    repo_name: str

class EmbedRequest(BaseModel):
    text:  str

class SearchRequest(BaseModel):
    question: str
    repo_name: Optional[str] = None

class DocRequest(BaseModel):
    repo_name: str
    file: str

class TestRequest(BaseModel):
    repo_name: str
    file: str

class BugRequest(BaseModel):
    repo_name: str
    error_message: str
