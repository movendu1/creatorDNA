import os
import random
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any
from app.models.models import Creator
from app.services.providers.base import PostProvider
from app.config import settings

class TwitterProvider(PostProvider):
    def fetch_posts(self, creator: Creator) -> List[Dict[str, Any]]:
        # TODO: Real Twitter/X API v2 Integration steps:
        # 1. Register a developer account on the Twitter Developer Portal (https://developer.twitter.com).
        # 2. Obtain a Bearer Token (requires Basic or Pro access for user tweet timeline endpoints).
        # 3. Request user profile ID first:
        #    Endpoint: GET https://api.twitter.com/2/users/by/username/{username}
        # 4. Fetch the timeline:
        #    Endpoint: GET https://api.twitter.com/2/users/{user_id}/tweets?max_results=100&tweet.fields=created_at,public_metrics
        #    Headers: Authorization: Bearer {TWITTER_BEARER_TOKEN}
        # 5. Parse the returned tweets and convert metrics into standard schema fields.
        
        twitter_token = os.getenv("TWITTER_BEARER_TOKEN")
        if not twitter_token:
            if settings.ENABLE_MOCK_INGESTION:
                return self._generate_mock_tweets(creator)
            raise NotImplementedError(
                "Requires X/Twitter API credentials. Please set TWITTER_BEARER_TOKEN in the environment. "
                "See TODO comments in app/services/providers/twitter.py for setup details."
            )
            
        raise NotImplementedError("Real X/Twitter integration is a stub. Bearer token found but not implemented.")

    def _generate_mock_tweets(self, creator: Creator) -> List[Dict[str, Any]]:
        posts = []
        formats = ["text", "image", "thread"]
        
        tweets = [
            "Build in public. It's the highest leverage marketing strategy. You don't just sell a product, you sell the journey.",
            "Write simple. Speak clearly. Focus on results.\n\nEverything else is noise.",
            "1/8: How I built a $15k/mo SaaS in 90 days as a solo developer.\n\nA thread on planning, execution, and marketing 👇",
            "The best marketing is a product so good that people feel stupid not recommending it. Moat through quality.",
            "Your profile banner is your billboard. Your pinned tweet is your landing page. Stop writing random thoughts and optimize your profile funnel.",
            "Most startups fail because they build things nobody wants. Validating is cheap: build a landing page, run some ads, collect emails before writing a single line of code.",
            "99% of people are consumers. 1% are creators. Be part of the 1%. It changes your entire career trajectory.",
            "If you want to write better hooks:\n1. Open with a contrarian statement\n2. Introduce a specific number\n3. Agitate a common pain point\n4. Offer an immediate outcome",
            "Focus on distribution first. If you have 10,000 engaged followers, you can sell anything. If you have 0, you can't sell even the best product in the world."
        ]

        now = datetime.now(timezone.utc)
        for i in range(30):  # Generate 30 realistic mock tweets/threads
            posted_at = now - timedelta(days=i, hours=random.randint(1, 23))
            fmt = random.choice(formats)
            
            likes = random.randint(100, 5000)
            comments = random.randint(5, 450)
            shares = random.randint(10, 800)  # Reposts
            views = likes * random.randint(50, 150)
            
            content = tweets[i % len(tweets)]
            if fmt == "thread" and not content.startswith("1/"):
                content = f"1/3: {content}\n\nHere is what we learned from analyzing over 50 projects this quarter."
            
            posts.append({
                "platform_post_id": f"tw_post_{creator.handle}_{i}",
                "content_text": content,
                "format_type": fmt,
                "posted_at": posted_at,
                "likes": likes,
                "comments": comments,
                "shares": shares,
                "views": views,
                "raw_metadata": {
                    "mocked": True,
                    "tweet_id": f"mock_tweet_{i}",
                    "author": creator.handle
                }
            })
        return posts
