import threading
import time
import logging
import re
from typing import Callable, Optional, Set

try:
    import pyperclip
    PYPERCLIP_AVAILABLE = True
except ImportError:
    PYPERCLIP_AVAILABLE = False

class ClipboardMonitor:
    def __init__(self, url_callback: Callable[[str], None]):
        self.url_callback = url_callback
        self.is_monitoring = False
        self.monitor_thread: Optional[threading.Thread] = None
        self.last_clipboard = ""
        self.seen_urls: Set[str] = set()
        self.url_pattern = re.compile(
            r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        )
        
        if not PYPERCLIP_AVAILABLE:
            logging.warning("pyperclip not available, clipboard monitoring disabled")
    
    def start_monitoring(self):
        if not PYPERCLIP_AVAILABLE:
            logging.error("Cannot start clipboard monitoring: pyperclip not installed")
            return False
        
        if self.is_monitoring:
            logging.warning("Clipboard monitoring already active")
            return False
        
        self.is_monitoring = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        logging.info("Clipboard monitoring started")
        return True
    
    def stop_monitoring(self):
        self.is_monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=2)
        logging.info("Clipboard monitoring stopped")
    
    def _monitor_loop(self):
        while self.is_monitoring:
            try:
                current_clipboard = pyperclip.paste()
                
                if current_clipboard and current_clipboard != self.last_clipboard:
                    self.last_clipboard = current_clipboard
                    
                    urls = self.url_pattern.findall(current_clipboard)
                    
                    for url in urls:
                        if url not in self.seen_urls and self._is_video_url(url):
                            self.seen_urls.add(url)
                            logging.info(f"Detected video URL in clipboard: {url}")
                            
                            try:
                                self.url_callback(url)
                            except Exception as e:
                                logging.error(f"Error in URL callback: {e}")
                
                time.sleep(0.5)
                
            except Exception as e:
                logging.error(f"Error in clipboard monitor: {e}")
                time.sleep(1)
    
    def _is_video_url(self, url: str) -> bool:
        video_domains = [
            'youtube.com', 'youtu.be', 'vimeo.com', 'dailymotion.com',
            'tiktok.com', 'instagram.com', 'facebook.com', 'twitter.com',
            'reddit.com', 'twitch.tv', 'streamable.com', 'gfycat.com',
            'xvideos.com', 'pornhub.com', 'xnxx.com', 'redtube.com',
            'xhamster.com', 'youporn.com', 'spankbang.com', 'eporner.com',
            'txxx.com', 'beeg.com', 'tube8.com'
        ]
        
        url_lower = url.lower()
        return any(domain in url_lower for domain in video_domains)
    
    def clear_history(self):
        self.seen_urls.clear()
        self.last_clipboard = ""
