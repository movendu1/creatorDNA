import re
import json
import logging
from typing import List, Dict, Any
from app.config import settings

logger = logging.getLogger(__name__)

def analyze_audience(posts: List[Any], platform: str, handle: str) -> Dict[str, Any]:
    """
    Infers target audience description, pain points, outcomes, and topics.
    Returns:
        {
            "target_audience": "...",
            "pain_points": ["...", "..."],
            "promised_outcomes": ["...", "..."],
            "topics": ["...", "..."]
        }
    """
    gemini_key = getattr(settings, "GEMINI_API_KEY", "")
    has_gemini = gemini_key and gemini_key != "placeholder" and gemini_key.strip()
    
    openai_key = getattr(settings, "OPENAI_API_KEY", "")
    has_openai = openai_key and openai_key != "sk-proj-placeholder" and openai_key.strip()
    
    if not has_gemini and not has_openai:
        logger.info(f"No LLM keys configured. Running HEURISTIC Audience Analyzer for {handle}.")
        return _run_heuristic_analysis(posts, platform, handle)

    try:
        return _run_llm_analysis(posts, platform, handle)
    except Exception as e:
        logger.error(f"LLM audience analysis failed: {e}. Falling back to heuristics.")
        return _run_heuristic_analysis(posts, platform, handle)


def _run_heuristic_analysis(posts: List[Any], platform: str, handle: str) -> Dict[str, Any]:
    # Default profiles depending on platform
    if platform == "linkedin":
        target = "Professional creators, B2B founders, marketing agency owners, and corporate leaders building a personal brand."
        pain = [
            "Lacking a consistent post writing routine",
            "Low post engagement and reach within their target industry",
            "Difficulty converting profile views into client pipeline or leads",
            "Struggling to find their unique positioning/tone of voice"
        ]
        outcomes = [
            "Building an authoritative, premium personal brand",
            "Unlocking consistent inbound client interest",
            "A repeatable framework-driven copywriting routine",
            "Growing an active, highly-engaged professional network"
        ]
        topics = ["LinkedIn Growth", "SaaS Marketing", "Personal Branding", "Corporate Leadership", "Organic Inbound"]
    elif platform == "twitter":
        target = "Indie hackers, developer advocates, startup solopreneurs, and tech builders launching projects in public."
        pain = [
            "Struggling to build a pre-launch email list of subscribers",
            "Lacking distribution channels and building in a vacuum",
            "High noise-to-signal ratio and difficulty writing viral hooks",
            "Lacking leverage to sell digital products or subscriptions"
        ]
        outcomes = [
            "Growing an audience of engaged builders and tech peers",
            "Successful product validation and product-led growth",
            "Mastering concise, punchy writing styles and threads",
            "Unlocking financial freedom through digital asset sales"
        ]
        topics = ["Building in Public", "Solopreneurship", "Tech Dev", "Copywriting", "SaaS Validation"]
    else:
        target = "Email newsletter publishers, digital curators, and content creators scaling their subscription database."
        pain = [
            "Low email open rates and click-through metrics",
            "High subscriber churn and stagnation in growth list",
            "Difficulty securing sponsors or monetizing the subscriber base",
            "Writer's block and struggling to structure weekly issues"
        ]
        outcomes = [
            "Building a highly-retained list of active readers",
            "Sponsor monetization strategies and paid memberships",
            "Clean, repeatable newsletter structural frameworks",
            "High authority curation in their specific market niche"
        ]
        topics = ["Email Marketing", "Newsletter Monetization", "Content Curation", "Subscription Growth", "Copywriting"]

    # If posts exist, we can extract custom topics based on simple keyword parsing
    if posts:
        all_text = " ".join((p.content_text or "").lower() for p in posts)
        # Check for specific tech / startup / copywriting keywords
        keywords = {
            "SaaS": ["saas", "software", "product"],
            "Solopreneurship": ["solo", "indie", "solopreneur", "freelance"],
            "Copywriting": ["write", "hook", "copy", "format", "story"],
            "Marketing": ["market", "client", "sales", "revenue", "inbound"],
            "AI/Automation": ["ai", "gpt", "model", "prompt", "llm", "automation"],
            "No-Code": ["nocode", "no-code", "bubble", "webflow"],
            "Creator Economy": ["audience", "followers", "creator", "brand", "distrib"]
        }
        custom_topics = []
        for topic, words in keywords.items():
            if any(w in all_text for w in words):
                custom_topics.append(topic)
                
        if len(custom_topics) >= 3:
            topics = custom_topics[:5]

    return {
        "target_audience": target,
        "pain_points": pain,
        "promised_outcomes": outcomes,
        "topics": topics
    }


def _run_llm_analysis(posts: List[Any], platform: str, handle: str) -> Dict[str, Any]:
    gemini_key = getattr(settings, "GEMINI_API_KEY", "")
    has_gemini = gemini_key and gemini_key != "placeholder" and gemini_key.strip()
    
    # Send top 20 posts snippets
    sorted_posts = sorted(posts, key=lambda p: (p.likes or 0), reverse=True)[:20]
    snippets = []
    for idx, p in enumerate(sorted_posts):
        text = (p.content_text or "").strip()
        if text:
            snippets.append(f"Post {idx}: \"{text[:400]}\"")
            
    input_text = "\n\n".join(snippets)
    
    system_instruction = (
        "You are an expert audience positioning analyzer.\n"
        "Analyze the creator's posts to infer who they write for, what pain points they agitate, what results they promise, and what primary topics they discuss.\n"
        "Return ONLY a valid JSON object matching this schema:\n"
        "{\n"
        "  \"target_audience\": \"A concise 1-2 sentence description of who the creator's target audience is\",\n"
        "  \"pain_points\": [\"pain point 1\", \"pain point 2\", \"pain point 3\", \"pain point 4\"],\n"
        "  \"promised_outcomes\": [\"outcome 1\", \"outcome 2\", \"outcome 3\", \"outcome 4\"],\n"
        "  \"topics\": [\"topic 1\", \"topic 2\", \"topic 3\", \"topic 4\", \"topic 5\"]\n"
        "}\n"
        "Do not include markdown markers or backticks."
    )
    user_prompt = f"Analyze the audience profile of creator @{handle} on {platform} based on their post snippets:\n\n{input_text}"

    if has_gemini:
        from google import genai
        from google.genai import types
        client = genai.Client(api_key=gemini_key)
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.1
            )
        )
        content = response.text.strip()
    else:
        from langchain_openai import ChatOpenAI
        from langchain_core.prompts import ChatPromptTemplate
        
        llm = ChatOpenAI(
            api_key=settings.OPENAI_API_KEY,
            model="gpt-4o-mini",
            temperature=0.1
        )
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_instruction),
            ("user", user_prompt)
        ])
        
        chain = prompt | llm
        response = chain.invoke({})
        content = response.content.strip()
    
    content = re.sub(r"^```json\s*", "", content)
    content = re.sub(r"\s*```$", "", content)
    
    return json.loads(content)
