from pydantic import BaseModel
from typing import List


class ArticleRequest(BaseModel):
    """What the frontend sends to us: just a topic."""
    topic: str


class ArticleResponse(BaseModel):
    """What we send back to the frontend: the generated article."""
    seo_title: str
    meta_description: str
    target_keywords: List[str]
    optimized_article: str
    topic: str
