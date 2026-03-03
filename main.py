from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import articles

app = FastAPI()

# Connect the articles router
app.include_router(articles.router)

# CORS configuration: allow the frontend to talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def read_root():
    return {"message": "CrewAI Content Production API is running!"}
