from dotenv import load_dotenv
load_dotenv()

from crewai import Agent, Task, Crew, Process, LLM
from crewai.tools import tool
from pydantic import BaseModel, Field
from typing import List


# ============================================================
# KNOWLEDGE BASES (simulated data)
# ============================================================

TOPIC_RESEARCH_DB = {
    "Remote Team Collaboration": {
        "key_statistics": [
            "74% of companies plan to maintain hybrid or fully remote work in 2026 (Gartner)",
            "Remote teams that use structured collaboration tools are 32% more productive (McKinsey)",
            "63% of remote workers say poor communication is their #1 challenge (Buffer State of Remote Work 2026)",
            "Companies with strong async communication practices save 5.2 hours per employee per week (Atlassian)",
        ],
        "expert_quotes": [
            '"The future of work isn\'t remote vs. office — it\'s about building systems that work regardless of location." — Satya Nadella, Microsoft CEO',
            '"Async-first communication is the single biggest productivity unlock for distributed teams." — Darren Murph, Head of Remote at GitLab',
        ],
        "best_practices": [
            "Establish clear async communication norms (when to use chat vs. email vs. video)",
            "Use shared project boards to make work visible across time zones",
            "Schedule regular sync meetings but keep them short (15-20 min max)",
            "Document decisions in a central knowledge base, not in chat threads",
            "Create overlap hours where all time zones are available for real-time collaboration",
        ],
        "common_mistakes": [
            "Over-relying on real-time meetings (leads to meeting fatigue)",
            "Not documenting decisions (creates information silos)",
            "Using too many tools (causes context switching and confusion)",
            "Ignoring time zone differences when scheduling",
        ],
        "related_topics": [
            "async communication",
            "project management tools",
            "distributed team culture",
            "hybrid work models",
        ],
    },
    "AI in Project Management": {
        "key_statistics": [
            "41% of project managers now use AI-powered tools daily in 2026 (PMI Pulse of the Profession)",
            "AI-assisted project planning reduces timeline overruns by 28% (Forrester)",
            "Teams using AI analytics spot risks 3x earlier than those using manual tracking (Deloitte)",
            "The AI project management market will reach $5.7B by 2028 (MarketsAndMarkets)",
        ],
        "expert_quotes": [
            '"AI won\'t replace project managers — but PMs who use AI will replace those who don\'t." — Antonio Nieto-Rodriguez',
            '"The real power of AI in PM is predictive analytics — seeing problems before they happen." — Dr. Svetlana Cicmil',
        ],
        "best_practices": [
            "Start with AI for repetitive tasks (status updates, risk flagging, resource allocation)",
            "Use AI analytics to identify bottlenecks and predict delays",
            "Keep humans in the loop for stakeholder communication and strategic decisions",
            "Train your team on AI tools — adoption is more important than the tool itself",
            "Measure AI impact with before/after metrics (delivery time, budget accuracy)",
        ],
        "common_mistakes": [
            "Trying to automate everything at once (start small, iterate)",
            "Ignoring data quality (AI is only as good as the data it's fed)",
            "Not training the team on new tools (leads to low adoption)",
            "Over-relying on AI predictions without human judgment",
        ],
        "related_topics": [
            "predictive analytics",
            "automated resource allocation",
            "AI-powered risk management",
            "intelligent project dashboards",
        ],
    },
}

SEO_KEYWORDS_DB = {
    "Remote Team Collaboration": {
        "primary_keyword": "remote team collaboration",
        "secondary_keywords": [
            "remote work best practices",
            "distributed team communication",
            "async collaboration tools",
            "virtual team management",
        ],
        "search_volume": "12,400 searches/month",
        "difficulty": "Medium (45/100)",
        "suggested_title_formats": [
            "[Number] Best Practices for Remote Team Collaboration in [Year]",
            "How to Build a High-Performing Remote Team: A Complete Guide",
            "Remote Team Collaboration: [Number] Strategies That Actually Work",
        ],
    },
    "AI in Project Management": {
        "primary_keyword": "AI project management",
        "secondary_keywords": [
            "AI tools for project managers",
            "artificial intelligence project management",
            "AI-powered project planning",
            "machine learning project management",
        ],
        "search_volume": "8,900 searches/month",
        "difficulty": "High (62/100)",
        "suggested_title_formats": [
            "How AI Is Transforming Project Management in [Year]",
            "[Number] Ways AI Can Improve Your Project Management",
            "The Complete Guide to AI in Project Management",
        ],
    },
}

BRAND_GUIDELINES = {
    "tone": "Professional but approachable. We're experts who explain things simply.",
    "audience": "Project managers, team leads, and operations directors at mid-to-large companies.",
    "dos": [
        "Use concrete examples and real statistics",
        "Write in active voice",
        "Include actionable takeaways",
        "Use headers and bullet points for scanability",
    ],
    "donts": [
        "Don't use jargon without explaining it",
        "Don't make claims without data to back them up",
        "Don't write walls of text — break it up",
        "Don't be overly salesy — educate first, sell second",
    ],
    "product_mention": "Mention BigProject Pro naturally where relevant, but don't make the article a sales pitch.",
}


# ============================================================
# TOOLS (functions the agents can call)
# ============================================================

@tool("research_topic")
def research_topic(topic: str) -> str:
    """Research a topic to find statistics, expert quotes, best practices, and common mistakes.

    Use this tool to gather research data for writing an article.

    Args:
        topic: The topic to research (e.g., 'Remote Team Collaboration').
    """
    data = TOPIC_RESEARCH_DB.get(topic)
    if not data:
        return f"No research data found for topic '{topic}'. Available topics: {list(TOPIC_RESEARCH_DB.keys())}"

    result = f"Research Brief: {topic}\n{'=' * 50}\n\n"
    result += "KEY STATISTICS:\n"
    for stat in data["key_statistics"]:
        result += f"  - {stat}\n"
    result += "\nEXPERT QUOTES:\n"
    for quote in data["expert_quotes"]:
        result += f"  - {quote}\n"
    result += "\nBEST PRACTICES:\n"
    for practice in data["best_practices"]:
        result += f"  - {practice}\n"
    result += "\nCOMMON MISTAKES:\n"
    for mistake in data["common_mistakes"]:
        result += f"  - {mistake}\n"
    result += "\nRELATED TOPICS:\n"
    for related in data["related_topics"]:
        result += f"  - {related}\n"
    return result


@tool("get_seo_keywords")
def get_seo_keywords(topic: str) -> str:
    """Get SEO keyword data for a topic including primary keyword,
    secondary keywords, search volume, and suggested title formats.

    Args:
        topic: The topic to get SEO data for (e.g., 'Remote Team Collaboration').
    """
    data = SEO_KEYWORDS_DB.get(topic)
    if not data:
        return f"No SEO data found for topic '{topic}'. Available topics: {list(SEO_KEYWORDS_DB.keys())}"

    result = f"SEO Keyword Data: {topic}\n{'=' * 50}\n\n"
    result += f"Primary Keyword: {data['primary_keyword']}\n"
    result += f"Search Volume: {data['search_volume']}\n"
    result += f"Difficulty: {data['difficulty']}\n\n"
    result += "Secondary Keywords:\n"
    for kw in data["secondary_keywords"]:
        result += f"  - {kw}\n"
    result += "\nSuggested Title Formats:\n"
    for title in data["suggested_title_formats"]:
        result += f"  - {title}\n"
    return result


@tool("get_brand_guidelines")
def get_brand_guidelines() -> str:
    """Get BigCompany Inc.'s brand voice guidelines for content writing.
    No arguments needed.
    """
    result = f"BigCompany Inc. Brand Guidelines\n{'=' * 50}\n\n"
    result += f"Tone: {BRAND_GUIDELINES['tone']}\n"
    result += f"Target Audience: {BRAND_GUIDELINES['audience']}\n\n"
    result += "DO:\n"
    for do in BRAND_GUIDELINES["dos"]:
        result += f"  - {do}\n"
    result += "\nDON'T:\n"
    for dont in BRAND_GUIDELINES["donts"]:
        result += f"  - {dont}\n"
    result += f"\nProduct Mention: {BRAND_GUIDELINES['product_mention']}\n"
    return result


# ============================================================
# STRUCTURED OUTPUT MODELS
# ============================================================

class ResearchBrief(BaseModel):
    topic: str = Field(description="The topic that was researched")
    summary: str = Field(description="A 2-3 sentence summary of the key findings")
    key_statistics: List[str] = Field(description="List of important statistics with sources")
    key_insights: List[str] = Field(description="List of key insights and best practices to cover")
    suggested_angle: str = Field(description="The recommended angle or hook for the article")


class ArticleDraft(BaseModel):
    title: str = Field(description="The article title")
    introduction: str = Field(description="The opening paragraph that hooks the reader")
    body: str = Field(description="The full article body with headers and sections")
    conclusion: str = Field(description="The closing paragraph with a call to action")


class EditedArticle(BaseModel):
    title: str = Field(description="The article title (may be improved)")
    full_article: str = Field(description="The complete edited article")
    changes_made: List[str] = Field(description="List of the key changes made during editing")


class SEOArticle(BaseModel):
    seo_title: str = Field(description="SEO-optimized article title (50-60 characters)")
    meta_description: str = Field(description="Meta description for search engines (150-160 characters)")
    target_keywords: List[str] = Field(description="List of target keywords used in the article")
    optimized_article: str = Field(description="The full SEO-optimized article")


# ============================================================
# MAIN FUNCTION: generate_article(topic)
# ============================================================

def generate_article(topic: str) -> dict:
    """
    Run the full CrewAI content production pipeline for a given topic.
    Returns a dictionary with the SEO-optimized article and metadata.
    """

    # Configure the LLM
    llm = LLM(model="openai/gpt-4o-mini", temperature=0.7)

    # Create the 4 agents
    content_researcher = Agent(
        role="Senior Content Researcher",
        goal=(
            "Research the given topic thoroughly and compile a comprehensive "
            "research brief with key statistics, expert quotes, best practices, "
            "and common mistakes."
        ),
        backstory=(
            "You are an experienced content researcher with a background in "
            "journalism. You worked at major tech publications for 8 years, "
            "where you developed a reputation for thorough, accurate research."
        ),
        llm=llm,
        tools=[research_topic],
        verbose=True,
        allow_delegation=False,
    )

    content_writer = Agent(
        role="Senior Content Writer",
        goal=(
            "Write a well-structured, engaging, and informative blog article "
            "based on the research brief provided."
        ),
        backstory=(
            "You are a senior tech writer with 12 years of experience writing "
            "for B2B SaaS companies. Your writing style is clear, engaging, and "
            "actionable."
        ),
        llm=llm,
        tools=[get_brand_guidelines],
        verbose=True,
        allow_delegation=False,
    )

    content_editor = Agent(
        role="Senior Content Editor",
        goal=(
            "Review the article draft for clarity, accuracy, grammar, "
            "logical flow, and adherence to brand voice."
        ),
        backstory=(
            "You are a meticulous editor with 15 years of experience in "
            "B2B content marketing. You have an eagle eye for factual errors, "
            "logical gaps, and unclear writing."
        ),
        llm=llm,
        tools=[get_brand_guidelines],
        verbose=True,
        allow_delegation=False,
    )

    seo_specialist = Agent(
        role="SEO Content Specialist",
        goal=(
            "Optimize the edited article for search engines by incorporating "
            "target keywords naturally, improving headings for SEO, and "
            "writing a compelling meta description."
        ),
        backstory=(
            "You are an SEO specialist with 10 years of experience in "
            "content optimization. You believe SEO and good writing go "
            "hand-in-hand."
        ),
        llm=llm,
        tools=[get_seo_keywords],
        verbose=True,
        allow_delegation=False,
    )

    # Create the 4 tasks
    research_task = Task(
        description=(
            "Research the following topic for a blog article:\n"
            "  Topic: {topic}\n\n"
            "Use the research_topic tool to gather comprehensive data "
            "about this topic. Compile a research brief that includes:\n"
            "  - Key statistics with sources\n"
            "  - Key insights and best practices\n"
            "  - A suggested angle for the article"
        ),
        expected_output=(
            "A comprehensive research brief with a summary, key statistics, "
            "key insights, and a suggested angle for the article."
        ),
        agent=content_researcher,
        output_pydantic=ResearchBrief,
    )

    writing_task = Task(
        description=(
            "Write a blog article about '{topic}' based on the "
            "research brief provided.\n\n"
            "Use the get_brand_guidelines tool to check BigCompany Inc.'s "
            "brand voice and writing rules before you start writing.\n\n"
            "Guidelines:\n"
            "  - Write approximately 600-800 words\n"
            "  - Start with a compelling introduction\n"
            "  - Use clear headings (##) to organize sections\n"
            "  - Include statistics from the research brief\n"
            "  - End with a conclusion that includes a call to action"
        ),
        expected_output=(
            "A complete blog article with a title, introduction, "
            "structured body with headings, and a conclusion."
        ),
        agent=content_writer,
        context=[research_task],
        output_pydantic=ArticleDraft,
    )

    editing_task = Task(
        description=(
            "Review and edit the article draft about '{topic}'.\n\n"
            "Use the get_brand_guidelines tool to verify the article "
            "follows BigCompany Inc.'s brand voice.\n\n"
            "Check for clarity, accuracy, flow, grammar, and brand voice.\n"
            "Return the improved article and a list of the key changes you made."
        ),
        expected_output=(
            "An edited, polished article with improved clarity, accuracy, "
            "and flow, plus a list of key changes made."
        ),
        agent=content_editor,
        context=[research_task, writing_task],
        output_pydantic=EditedArticle,
    )

    seo_task = Task(
        description=(
            "Optimize the edited article about '{topic}' for search engines.\n\n"
            "Use the get_seo_keywords tool to get target keywords and "
            "suggested title formats.\n\n"
            "Create an SEO-optimized title, write a meta description, "
            "and naturally incorporate keywords into the article."
        ),
        expected_output=(
            "An SEO-optimized article with an SEO title, meta description, "
            "target keywords, and the fully optimized article text."
        ),
        agent=seo_specialist,
        context=[research_task, editing_task],
        output_pydantic=SEOArticle,
    )

    # Create and run the crew
    content_crew = Crew(
        agents=[content_researcher, content_writer, content_editor, seo_specialist],
        tasks=[research_task, writing_task, editing_task, seo_task],
        process=Process.sequential,
        verbose=True,
    )

    result = content_crew.kickoff(inputs={"topic": topic})

    # Extract the final SEO article output
    if seo_task.output.pydantic:
        final = seo_task.output.pydantic
        return {
            "topic": topic,
            "seo_title": final.seo_title,
            "meta_description": final.meta_description,
            "target_keywords": final.target_keywords,
            "optimized_article": final.optimized_article,
        }
    else:
        return {
            "topic": topic,
            "seo_title": "",
            "meta_description": "",
            "target_keywords": [],
            "optimized_article": seo_task.output.raw,
        }
