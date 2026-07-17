from fastapi import FastAPI
from backend.services.github_service import clone_repository
from backend.models.request_models import RepoRequest
from backend.routes.github_routes import router
from backend.models.user_repo_model import UserRepo
from fastapi import Request
from fastapi.responses import JSONResponse
from backend.services.llm_service import LLMServiceError
from fastapi.middleware.cors import CORSMiddleware
from backend.routes.auth_routes import router as auth_router
app = FastAPI()

from backend.database import Base, engine
from backend.models.user_model import User

Base.metadata.create_all(bind=engine)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



app.include_router(router)
app.include_router(auth_router)
@app.get("/")
def home():
    return {"message": "Welcome to GitHub RAG API"}

@app.get("/hello")
def hello():
    return {"message": "Hello Jack!"}

@app.exception_handler(LLMServiceError)
async def llm_error_handler(request: Request, exc: LLMServiceError):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )


