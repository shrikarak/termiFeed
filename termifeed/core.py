import asyncio
import httpx
import feedparser
from dataclasses import dataclass, field
from datetime import datetime
from time import mktime
from typing import List

@dataclass
class Article:
    """Represents a single article from a feed."""
    title: str
    link: str
    summary: str
    date: datetime
    feed_title: str

    def __lt__(self, other):
        return self.date < other.date

@dataclass
class Feed:
    """Represents a feed with its articles."""
    url: str
    title: str
    articles: List[Article] = field(default_factory=list)

async def fetch_feed(client: httpx.AsyncClient, url: str) -> Feed:
    """
    Asynchronously fetches and parses a single feed.

    Args:
        client: An httpx.AsyncClient instance.
        url: The URL of the RSS/Atom feed.

    Returns:
        A Feed object containing the parsed articles. Returns an empty
        Feed if fetching or parsing fails.
    """
    try:
        response = await client.get(url, timeout=10.0)
        response.raise_for_status()
        
        parsed_feed = feedparser.parse(response.text)
        
        if parsed_feed.bozo:
            print(f"Warning: Feed at {url} may be malformed. Reason: {parsed_feed.bozo_exception}")

        feed_title = parsed_feed.feed.get('title', 'Untitled Feed')
        feed_obj = Feed(url=url, title=feed_title)
        
        for entry in parsed_feed.entries:
            # Safely get the publication date, trying multiple fields
            if hasattr(entry, 'published_parsed') and entry.published_parsed:
                dt_struct = entry.published_parsed
            elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
                dt_struct = entry.updated_parsed
            else:
                dt_struct = datetime.now().timetuple() # Fallback to now
            
            article = Article(
                title=entry.get('title', 'No Title'),
                link=entry.get('link', ''),
                summary=entry.get('summary', 'No Summary'),
                date=datetime.fromtimestamp(mktime(dt_struct)),
                feed_title=feed_title
            )
            feed_obj.articles.append(article)
            
        return feed_obj

    except httpx.HTTPStatusError as e:
        print(f"HTTP error fetching {url}: {e}")
    except httpx.RequestError as e:
        print(f"Request error fetching {url}: {e}")
    except Exception as e:
        print(f"An unexpected error occurred while processing {url}: {e}")
    
    return Feed(url=url, title=f"Failed: {url}")

async def fetch_all_feeds(urls: List[str]) -> List[Article]:
    """
    Fetches all feeds concurrently and returns a sorted list of all articles.

    Args:
        urls: A list of feed URLs to fetch.

    Returns:
        A list of all Article objects, sorted by date in descending order.
    """
    async with httpx.AsyncClient(http2=True, follow_redirects=True) as client:
        tasks = [fetch_feed(client, url) for url in urls]
        feeds = await asyncio.gather(*tasks)
        
        all_articles = []
        for feed in feeds:
            if feed and feed.articles:
                all_articles.extend(feed.articles)
                
        # Sort all articles by date, newest first
        all_articles.sort(key=lambda x: x.date, reverse=True)
        
        return all_articles
