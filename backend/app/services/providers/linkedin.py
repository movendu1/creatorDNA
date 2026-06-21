import os
import random
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any
from app.models.models import Creator
from app.services.providers.base import PostProvider
from app.config import settings

class LinkedInProvider(PostProvider):
    def fetch_posts(self, creator: Creator) -> List[Dict[str, Any]]:
        # TODO: Real LinkedIn API Integration steps:
        # 1. Register an application in the LinkedIn Developer Portal (https://developer.linkedin.com).
        # 2. Enable "Share on LinkedIn" and "Sign In with LinkedIn" (OAuth 2.0 flow).
        # 3. Retrieve a Member Access Token or a Page Access Token.
        # 4. Use the UGC Post API or Share API:
        #    Endpoint: GET https://api.linkedin.com/v2/ugcPosts?q=authors&authors=List(urn:li:person:YOUR_PERSON_ID)
        #    Headers: Authorization: Bearer {LINKEDIN_ACCESS_TOKEN}
        # 5. Parse the returned UGC posts and convert fields into the standard schema.
        
        linkedin_token = os.getenv("LINKEDIN_ACCESS_TOKEN")
        if not linkedin_token:
            if settings.ENABLE_MOCK_INGESTION:
                return self._generate_mock_posts(creator)
            raise NotImplementedError(
                "Requires LinkedIn API credentials. Please set LINKEDIN_ACCESS_TOKEN in the environment. "
                "See TODO comments in app/services/providers/linkedin.py for setup details."
            )
            
        raise NotImplementedError("Real LinkedIn integration is a stub. Access token found but not implemented.")

    def _generate_mock_posts(self, creator: Creator) -> List[Dict[str, Any]]:
        posts = []
        formats = ["text", "image", "carousel", "article", "video"]
        
        hooks = [
            "Here is the brutal truth about building a SaaS in 2026...",
            "Most founders fail because of one simple reason.",
            "I analyzed 100+ LinkedIn creators. Here is what I found:",
            "How to go from 0 to 10k followers in 6 months (without writing clickbait):",
            "Stop trying to build a 'startup'. Build a distribution engine instead."
        ]
        
        bodies = [
            "You don't need a huge team. You don't need venture capital. What you need is a clear problem, a repeatable distribution channel, and a product that actually delivers value. Focus on cash flow from day one.",
            "We spend weeks arguing about tech stacks and landing page colors. None of it matters if you aren't talking to customers every single day. Ship fast, iterate in public, and double down on what works.",
            "Visual content gets 3x more engagement. Carousel posts explain complex concepts cleanly. Text posts build raw authority. Thread style articles tell deep stories. Video shows the human behind the screen. Mix them up.",
            "The magic happens in the DMs and comments. Don't just post and ghost. Reply to every single comment on your posts. Engage on 5 other accounts in your niche. Community is the ultimate moat.",
            "Consistency > Intensity. Writing one post a week for a year is infinitely better than posting 3 times a day for a month and burning out. Find a sustainable publishing schedule and stick to it."
        ]

        now = datetime.now(timezone.utc)
        for i in range(25):  # Generate 25 realistic mock posts for testing
            posted_at = now - timedelta(days=i, hours=random.randint(1, 23))
            fmt = random.choice(formats)
            
            likes = random.randint(50, 1200)
            comments = random.randint(10, 300)
            shares = random.randint(5, 150)
            views = likes * random.randint(20, 100)
            
            content = f"{hooks[i % len(hooks)]}\n\n{bodies[i % len(bodies)]}"
            
            posts.append({
                "platform_post_id": f"li_post_{creator.handle}_{i}",
                "content_text": content,
                "format_type": fmt,
                "posted_at": posted_at,
                "likes": likes,
                "comments": comments,
                "shares": shares,
                "views": views,
                "raw_metadata": {
                    "mocked": True,
                    "linkedin_urn": f"urn:li:share:mock_{i}",
                    "author": creator.handle
                }
            })
        return posts
