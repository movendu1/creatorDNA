import os
import random
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any
from app.models.models import Creator
from app.services.providers.base import PostProvider
from app.config import settings

class NewsletterProvider(PostProvider):
    def fetch_posts(self, creator: Creator) -> List[Dict[str, Any]]:
        # TODO: Real Newsletter / Beehiiv / Substack API Integration steps:
        # 1. For RSS feeds, parse the XML from the URL:
        #    Use `feedparser` library: `feed = feedparser.parse(creator.profile_url)`
        # 2. For Substack API:
        #    Fetch from: GET https://{subdomain}.substack.com/api/v1/archive?sort=new&limit=50
        # 3. For Beehiiv API v2:
        #    Endpoint: GET https://api.beehiiv.com/v2/publications/{publication_id}/posts
        #    Headers: Authorization: Bearer {BEEHIIV_API_KEY}
        # 4. Standardize dates, content (strip HTML), and calculate approximate engagement.
        
        # We can detect if the URL looks like an RSS feed, substack API or beehiiv API.
        # Here we mock it unless specific credentials are set, or mock mode is disabled.
        beehiiv_key = os.getenv("BEEHIIV_API_KEY")
        
        if not beehiiv_key and "substack.com" not in (creator.profile_url or ""):
            # We treat Substack as public archive endpoints that don't need credentials,
            # but for RSS feeds, we would scrape or fetch. For Part 1, we fallback to mock.
            if settings.ENABLE_MOCK_INGESTION:
                return self._generate_mock_newsletters(creator)
            raise NotImplementedError(
                "Requires Newsletter API credentials or feed setup. Please set BEEHIIV_API_KEY for Beehiiv integrations. "
                "See TODO comments in app/services/providers/newsletter.py for RSS and Substack details."
            )
            
        raise NotImplementedError("Real Newsletter integration is a stub.")

    def _generate_mock_newsletters(self, creator: Creator) -> List[Dict[str, Any]]:
        posts = []
        formats = ["article"]
        
        titles = [
            "The Solopreneur Playbook: From $0 to $10k/month",
            "Why community is the ultimate marketing moat",
            "10 Copywriting frameworks that convert readers to buyers",
            "How to structure your newsletter for maximum engagement",
            "The shift in creator economy: micro-memberships vs sponsors"
        ]
        
        bodies = [
            "Building a solopreneur business starts with defining a tiny, specific problem for a clear audience. You don't need fancy tools. Start with a landing page, an email list, and a simple Stripe payment link. Deliver value consistently through weekly newsletters, and iterate your product based directly on subscriber replies.",
            "Moats in the digital age are shifting. Software is commoditizing, and distribution is becoming expensive. Community is the ultimate differentiator. When you build a tribe of people who talk to each other, learn together, and trust your curation, you build a business that cannot be copied by competitors or AI.",
            "Great copywriting is not about writing beautiful prose; it's about matching the reader's internal monologue. Use the PAS framework (Problem, Agitate, Solve) for quick hooks. Use AIDA (Attention, Interest, Desire, Action) for sales pages. Always write as if you are talking to a single friend.",
            "A high-performing newsletter has a predictable structure: 1. A catchy subject line (under 50 chars). 2. A strong intro setting the stakes. 3. One main lesson with bullet points. 4. An actionable call-to-action. 5. A postscript (P.S.) that drives curiosity. Keep it scannable and brief.",
            "Relying entirely on sponsors is a risky bet. If your open rate drops or a sponsor backs out, your revenue tanks. The trend is moving toward micro-memberships. Charge a small monthly fee ($5-10/mo) for premium deep dives, raw templates, or a private Discord. This recurring revenue is highly predictable."
        ]

        now = datetime.now(timezone.utc)
        for i in range(10):  # Generate 10 mock articles
            posted_at = now - timedelta(days=i * 7, hours=random.randint(1, 23)) # Weekly newsletters
            fmt = "article"
            
            # Newsletter engagement: likes/comments are generally lower than social networks
            likes = random.randint(10, 150)
            comments = random.randint(2, 25)
            shares = random.randint(1, 15)
            views = random.randint(300, 5000) # Opens
            
            content = f"Title: {titles[i % len(titles)]}\n\n{bodies[i % len(bodies)]}"
            
            posts.append({
                "platform_post_id": f"nl_post_{creator.handle}_{i}",
                "content_text": content,
                "format_type": fmt,
                "posted_at": posted_at,
                "likes": likes,
                "comments": comments,
                "shares": shares,
                "views": views,
                "raw_metadata": {
                    "mocked": True,
                    "title": titles[i % len(titles)],
                    "url": f"{creator.profile_url or 'https://newsletter.com'}/p/issue-{i}",
                    "author": creator.handle
                }
            })
        return posts
