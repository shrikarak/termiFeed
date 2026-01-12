import asyncio
from datetime import datetime
from functools import partial
import os
import sys

from bs4 import BeautifulSoup
from textual.app import App, ComposeResult
from textual.containers import Container
from textual.widgets import Header, Footer, Static, ListView, ListItem
from textual.binding import Binding

from termifeed.core import fetch_all_feeds, Article

# --- Helper Functions ---

def read_feed_urls(filename="feeds.txt"):
    """Reads a list of feed URLs from a file."""
    if not os.path.exists(filename):
        # If the user's config doesn't exist, use the sample as a fallback
        sample_filename = "feeds.sample.txt"
        if not os.path.exists(sample_filename):
            return []
        filename = sample_filename
    
    with open(filename, "r") as f:
        urls = [line.strip() for line in f if line.strip() and not line.startswith("#")]
    return urls

def clean_html(html_content: str) -> str:
    """Strips HTML tags from content to display plain text."""
    if not html_content:
        return ""
    soup = BeautifulSoup(html_content, "html.parser")
    return soup.get_text(separator="\n", strip=True)

# --- UI Widgets ---

class ArticleItem(ListItem):
    """A ListItem that displays an article's title, date, and feed source."""
    def __init__(self, article: Article):
        super().__init__()
        self.article = article

    def compose(self) -> ComposeResult:
        yield Static(self.article.title, classes="article-title")
        yield Static(f"[{self.article.feed_title}] - {self.article.date.strftime('%Y-%m-%d %H:%M')}", classes="article-meta")


class ArticleView(Container):
    """A widget to display the content of a single article."""
    def __init__(self):
        super().__init__()
        self._content_area = Static(id="article-content")

    def compose(self) -> ComposeResult:
        yield self._content_area

    def show_article(self, article: Article):
        """Cleans and displays the article summary."""
        cleaned_summary = clean_html(article.summary)
        title = f"[bold]{article.title}[/bold]\n"
        meta = f"[italic]{article.feed_title} | {article.date.strftime('%Y-%m-%d')}[/italic]\n\n"
        self._content_area.update(title + meta + cleaned_summary)


# --- Main Application ---

class TermiFeedApp(App):
    """A modern, terminal-based feed aggregator."""

    CSS_PATH = "termifeed.css"
    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("r", "refresh", "Refresh"),
        Binding("d", "toggle_dark", "Toggle Dark Mode"),
        Binding("v", "view_article", "View Article"),
        Binding("escape", "back_to_list", "Back to List", show=False),
    ]

    def __init__(self, urls: list):
        super().__init__()
        self.feed_urls = urls
        self.all_articles = []
        self.article_list_view = ListView(id="article-list")
        self.article_detail_view = ArticleView()

    def compose(self) -> ComposeResult:
        yield Header()
        yield Container(self.article_list_view, self.article_detail_view, id="main-container")
        yield Footer()

    def on_mount(self) -> None:
        """Called when the app is first mounted. Fetches initial feeds."""
        self.set_status("Loading feeds...")
        self.run_worker(self.load_feeds)

    def set_status(self, message: str):
        """Helper to show a status message in the footer."""
        self.query_one(Footer).show_message(message)

    async def load_feeds(self) -> None:
        """Asynchronously fetches all feeds and populates the list."""
        self.set_status(f"Fetching {len(self.feed_urls)} feeds...")
        self.all_articles = await fetch_all_feeds(self.feed_urls)
        
        # We need to run UI updates on the main thread
        self.call_from_thread(self.populate_article_list)

    def populate_article_list(self) -> None:
        """Clears and repopulates the article list view."""
        self.article_list_view.clear()
        for article in self.all_articles:
            self.article_list_view.append(ArticleItem(article))
        self.set_status(f"Loaded {len(self.all_articles)} articles. Press 'v' to view.")
        
        # Switch to list view layout
        self.query_one("#main-container").remove_class("viewing-article")

    # --- Actions ---

    async def action_refresh(self) -> None:
        """Action to refresh all feeds."""
        self.run_worker(self.load_feeds)

    def action_toggle_dark(self) -> None:
        """Action to toggle dark mode."""
        self.dark = not self.dark

    def action_view_article(self) -> None:
        """Action to view the highlighted article."""
        highlighted_item = self.article_list_view.highlighted_child
        if isinstance(highlighted_item, ArticleItem):
            self.article_detail_view.show_article(highlighted_item.article)
            self.query_one("#main-container").add_class("viewing-article")

    def action_back_to_list(self) -> None:
        """Action to return to the article list from the detail view."""
        self.query_one("#main-container").remove_class("viewing-article")
        self.article_list_view.focus()


if __name__ == "__main__":
    # Load feed URLs from config file
    feed_urls = read_feed_urls()
    if not feed_urls:
        print("Error: No feed URLs found.")
        print("Please create a 'feeds.txt' file with a list of RSS/Atom feed URLs, or use the 'feeds.sample.txt' as a template.")
        sys.exit(1)
    
    app = TermiFeedApp(urls=feed_urls)
    app.run()
