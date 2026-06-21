import re
from typing import Tuple

def parse_creator_input(input_str: str) -> Tuple[str, str, str]:
    """
    Parses user input to extract (platform, handle, profile_url).
    Returns a tuple (platform, handle, profile_url) or raises ValueError.
    """
    input_str = input_str.strip()

    if not input_str:
        raise ValueError("Input cannot be empty")

    # Check for raw X/Twitter handle starting with @
    if input_str.startswith("@"):
        handle = input_str[1:]
        if not re.match(r"^[a-zA-Z0-9_]{1,15}$", handle):
            raise ValueError("Invalid X/Twitter handle format")
        return "twitter", handle, f"https://x.com/{handle}"

    # Check for X/Twitter URL
    twitter_match = re.match(
        r"^(https?://)?(www\.)?(twitter\.com|x\.com)/([a-zA-Z0-9_]{1,15})/?(\?.*)?$",
        input_str,
        re.IGNORECASE
    )
    if twitter_match:
        handle = twitter_match.group(4)
        return "twitter", handle, f"https://x.com/{handle}"

    # Check for LinkedIn URL
    linkedin_match = re.match(
        r"^(https?://)?(www\.)?linkedin\.com/in/([a-zA-Z0-9\-_\u00C0-\u00FF%]+)/?(\?.*)?$",
        input_str,
        re.IGNORECASE
    )
    if linkedin_match:
        handle = linkedin_match.group(3)
        return "linkedin", handle, f"https://www.linkedin.com/in/{handle}"

    # Check for Substack, Beehiiv or Medium newsletters
    newsletter_match = re.match(
        r"^(https?://)?([a-zA-Z0-9\-]+\.)?(substack\.com|beehiiv\.com|medium\.com)/?([a-zA-Z0-9\-_]+)?/?.*$",
        input_str,
        re.IGNORECASE
    )
    if newsletter_match:
        subdomain = newsletter_match.group(2)
        domain = newsletter_match.group(3)
        path = newsletter_match.group(4)
        
        if subdomain:
            handle = subdomain.rstrip(".")
        elif path:
            handle = path
        else:
            handle = "newsletter"
            
        url = input_str if input_str.startswith("http") else f"https://{input_str}"
        return "newsletter", handle, url

    # Generic HTTP URL (assumed newsletter / RSS feed)
    if re.match(r"^(https?://)[a-zA-Z0-9\-._~:/?#\[\]@!$&'()*+,;=]+$", input_str):
        domain_match = re.search(r"https?://(?:www\.)?([^/:\s]+)", input_str)
        handle = domain_match.group(1) if domain_match else "newsletter"
        return "newsletter", handle, input_str

    raise ValueError(
        "Invalid format. Please provide a valid LinkedIn URL (linkedin.com/in/...), "
        "X/Twitter URL (x.com/...), newsletter URL, or @handle."
    )
