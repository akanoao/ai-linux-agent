"""Browser operation tools."""
import subprocess
import shutil
import webbrowser
from typing import Optional


def detect_browser() -> Optional[str]:
    """
    Detect available web browser.
    
    Returns:
        Browser command or None
    """
    browsers = ["firefox", "chromium", "google-chrome", "brave", "opera"]
    
    for browser in browsers:
        if shutil.which(browser):
            return browser
    
    return None


def open_url(url: str) -> str:
    """
    Open a URL in the default web browser.
    
    Args:
        url: URL to open
        
    Returns:
        Success message or error
    """
    try:
        # Validate URL format
        if not url.startswith(("http://", "https://", "file://")):
            url = "https://" + url
        
        # Try using webbrowser module first
        try:
            webbrowser.open(url)
            return f"Opened URL: {url}"
        except:
            pass
        
        # Fallback to detecting browser manually
        browser = detect_browser()
        
        if not browser:
            return "No web browser found on the system"
        
        subprocess.Popen(
            [browser, url],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True
        )
        
        return f"Opened URL in {browser}: {url}"
    except Exception as e:
        return f"Error opening URL: {str(e)}"


def search_web(query: str) -> str:
    """
    Perform a web search using the default browser.
    
    Args:
        query: Search query
        
    Returns:
        Success message or error
    """
    try:
        # Use DuckDuckGo as default search engine
        search_url = f"https://duckduckgo.com/?q={query.replace(' ', '+')}"
        return open_url(search_url)
    except Exception as e:
        return f"Error performing web search: {str(e)}"
