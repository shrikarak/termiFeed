# TermiFeed: A Modern Terminal-Based Feed Aggregator

`TermiFeed` is a fast, modern, and minimalist feed aggregator that runs directly in your terminal. It is inspired by the concepts of early content syndication systems (like those described in expired patents such as Netscape's U.S. Patent No. 6,687,745) but is built with modern, asynchronous Python technologies.

This project was created for developers, system administrators, and other power users who prefer keyboard-driven, distraction-free interfaces for consuming information from blogs, news sites, and project updates.

## Features

*   **Asynchronous Fetching:** Fetches content from multiple feeds concurrently for a fast, non-blocking user experience.
*   **RSS and Atom Support:** Uses the robust `feedparser` library to handle both major feed formats.
*   **Modern TUI:** Built with the `textual` framework to provide a rich, interactive, and polished application inside the terminal.
*   **Distraction-Free Reading:** Cleans article content by stripping HTML tags, presenting a clean, readable text-only view.
*   **Keyboard-Driven:** Designed for efficient navigation and operation without needing a mouse.
*   **Customizable:** Easily manage your feed sources by editing a simple `feeds.txt` file.

## Project Structure
```
termiFeed/
├── termifeed/
│   ├── __init__.py
│   ├── core.py             # Core logic for fetching and parsing feeds
│   └── termifeed.css       # CSS for styling the Textual UI
├── tests/
│   └── test_core.py        # Unit tests
├── main.py                 # Main application entrypoint (TUI)
├── feeds.sample.txt        # A sample file to list your feed URLs
├── README.md
└── requirements.txt
```

## Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/shrikarak/termiFeed.git
    cd termiFeed
    ```

2.  **Install dependencies:**
    It is recommended to use a virtual environment.
    ```bash
    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    ```

## Usage Guide

1.  **Configure Your Feeds:**
    Create a file named `feeds.txt` in the root of the project directory. You can do this by copying the sample file:
    ```bash
    cp feeds.sample.txt feeds.txt
    ```
    Now, open `feeds.txt` with a text editor and add the URLs of your favorite RSS or Atom feeds, one per line.

2.  **Run the Application:**
    Once your `feeds.txt` is configured, run the main application:
    ```bash
    python main.py
    ```

The application will launch, fetch the articles from your feeds, and display them in a list sorted by publication date.

### Keyboard Shortcuts

*   **Up/Down Arrows**: Navigate the article list.
*   **v** or **Enter**: View the selected article's content.
*   **Escape**: Go back to the article list from the article view.
*   **r**: Refresh all feeds to fetch the latest articles.
*   **d**: Toggle between light and dark mode.
*   **q**: Quit the application.
