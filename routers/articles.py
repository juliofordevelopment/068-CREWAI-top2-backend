from fastapi import APIRouter
import schemas
from crew import generate_article, TOPIC_RESEARCH_DB

router = APIRouter(
    prefix="/articles"
)


@router.get("/topics")
def get_available_topics():
    """
    Returns the list of topics that have research data available.
    The frontend can use this to show a dropdown of available topics.
    """
    return {"topics": list(TOPIC_RESEARCH_DB.keys())}


@router.post("/generate", response_model=schemas.ArticleResponse)
def generate(request: schemas.ArticleRequest):
    """
    Generate a full SEO-optimized article for the given topic.

    This endpoint:
    1. Receives a topic from the frontend.
    2. Runs the CrewAI pipeline (Research → Write → Edit → SEO).
    3. Returns the generated article with SEO metadata.

    Note: This takes a few minutes because the CrewAI pipeline
    runs 4 agents sequentially, each making LLM calls.
    """
    result = generate_article(request.topic)
    return result
