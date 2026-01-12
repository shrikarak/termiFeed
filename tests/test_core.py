import pytest
import httpx
from termifeed.core import fetch_feed, fetch_all_feeds

# A sample RSS feed in XML format for testing
SAMPLE_RSS_XML = """<?xml version="1.0" encoding="UTF-8" ?>
<rss version="2.0">
<channel>
  <title>Test Feed</title>
  <link>http://www.example.com/</link>
  <description>This is a test feed.</description>
  <item>
    <title>Test Article 1</title>
    <link>http://www.example.com/test1</link>
    <summary>This is the summary of the first article.</summary>
    <pubDate>Sun, 10 Jan 2024 10:00:00 GMT</pubDate>
  </item>
  <item>
    <title>Test Article 2</title>
    <link>http://www.example.com/test2</link>
    <summary>This is the summary of the second article.</summary>
    <pubDate>Sat, 09 Jan 2024 12:00:00 GMT</pubDate>
  </item>
</channel>
</rss>
"""

ANOTHER_SAMPLE_RSS_XML = """<?xml version="1.0" encoding="UTF-8" ?>
<rss version="2.0">
<channel>
  <title>Another Test Feed</title>
  <link>http://www.anotherexample.com/</link>
  <description>This is another test feed.</description>
  <item>
    <title>Another Article</title>
    <link>http://www.anotherexample.com/article</link>
    <summary>Summary of another article.</summary>
    <pubDate>Mon, 11 Jan 2024 15:00:00 GMT</pubDate>
  </item>
</channel>
</rss>
"""

@pytest.mark.asyncio
async def test_fetch_feed_success(httpx_mock):
    """Tests successfully fetching and parsing a single feed."""
    test_url = "http://test.com/rss"
    httpx_mock.add_response(url=test_url, text=SAMPLE_RSS_XML)

    async with httpx.AsyncClient() as client:
        feed = await fetch_feed(client, test_url)

    assert feed is not None
    assert feed.title == "Test Feed"
    assert len(feed.articles) == 2
    assert feed.articles[0].title == "Test Article 1"
    assert feed.articles[0].summary == "This is the summary of the first article."
    assert feed.articles[1].title == "Test Article 2"

@pytest.mark.asyncio
async def test_fetch_feed_http_error(httpx_mock):
    """Tests handling of an HTTP 404 error."""
    test_url = "http://test.com/notfound"
    httpx_mock.add_response(url=test_url, status_code=404)

    async with httpx.AsyncClient() as client:
        feed = await fetch_feed(client, test_url)
    
    assert feed is not None
    assert feed.title == f"Failed: {test_url}"
    assert len(feed.articles) == 0

@pytest.mark.asyncio
async def test_fetch_feed_malformed_xml(httpx_mock):
    """Tests handling of malformed XML content."""
    test_url = "http://test.com/malformed"
    httpx_mock.add_response(url=test_url, text="<rss><channel>...This is not valid xml")

    async with httpx.AsyncClient() as client:
        feed = await fetch_feed(client, test_url)
        
    assert feed is not None
    # Even if malformed, feedparser tries its best. We just check it doesn't crash.
    # The title might be derived or default.
    assert "Test Feed" not in feed.title


@pytest.mark.asyncio
async def test_fetch_all_feeds_concurrently_and_sorts(httpx_mock):
    """Tests that multiple feeds are fetched concurrently and the final article list is sorted."""
    url1 = "http://test.com/feed1"
    url2 = "http://test.com/feed2"
    httpx_mock.add_response(url=url1, text=SAMPLE_RSS_XML)
    httpx_mock.add_response(url=url2, text=ANOTHER_SAMPLE_RSS_XML)

    urls = [url1, url2]
    all_articles = await fetch_all_feeds(urls)

    assert len(all_articles) == 3
    # "Another Article" is the newest and should be first
    assert all_articles[0].title == "Another Article"
    # "Test Article 1" is the second newest
    assert all_articles[1].title == "Test Article 1"
    # "Test Article 2" is the oldest
    assert all_articles[2].title == "Test Article 2"
