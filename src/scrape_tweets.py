# -------------------------
# x_scraper.py
# -------------------------

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
import pandas as pd
import time
import re
import random
from datetime import datetime
import os

# ---------------- Config ----------------
HASHTAGS = ["nifty50", "sensex", "intraday", "banknifty"]
SCROLL_PAUSE_TIME = 2  # seconds
MAX_TWEETS_PER_HASHTAG = 500
CSV_FILE = "tweets.csv"
PARQUET_FILE = "tweets.parquet"

# ---------------- Chrome Options ----------------
chrome_options = Options()
chrome_options.add_argument("--disable-blink-features=AutomationControlled")
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--disable-dev-shm-usage")
chrome_options.add_argument("--window-size=1920,1080")
chrome_options.add_argument("--enable-unsafe-swiftshader")
chrome_options.add_argument(
    "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.7258.155 Safari/537.36"
)
# Use a dedicated temp profile to avoid DevToolsActivePort issues
profile_path = os.path.join(os.getcwd(), "selenium_temp_profile")
os.makedirs(profile_path, exist_ok=True)
chrome_options.add_argument(f"user-data-dir={profile_path}")

# Uncomment for headless mode
# chrome_options.add_argument("--headless=new")

# ---------------- ChromeDriver Setup ----------------
service = Service(executable_path="./chromedriver.exe")  # local chromedriver
driver = webdriver.Chrome(service=service, options=chrome_options)

# ---------------- Inject CSS to reduce text size ----------------
def reduce_text_size():
    driver.execute_script("""
        var css = '* { font-size: 10px !important; line-height: 1 !important; } \
                  img { max-width: 50px !important; max-height: 50px !important; }',
            head = document.head || document.getElementsByTagName('head')[0],
            style = document.createElement('style');
        style.type = 'text/css';
        if (style.styleSheet) {
            style.styleSheet.cssText = css;
        } else {
            style.appendChild(document.createTextNode(css));
        }
        head.appendChild(style);
    """)

# ---------------- Functions ----------------
def scroll_page():
    """Scrolls page to load more tweets"""
    last_height = driver.execute_script("return document.body.scrollHeight")
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(SCROLL_PAUSE_TIME + random.uniform(1, 3))  # random delay to reduce rate limit
    new_height = driver.execute_script("return document.body.scrollHeight")
    return new_height != last_height

def parse_tweet_element(tweet):
    """Extract tweet info from element"""
    try:
        content = tweet.find_element(By.CSS_SELECTOR, 'div[data-testid="tweetText"]').text
    except:
        content = ""
    
    try:
        timestamp = tweet.find_element(By.TAG_NAME, "time").get_attribute("datetime")
    except:
        timestamp = None
    
    try:
        username = tweet.find_element(By.CSS_SELECTOR, 'div[data-testid*="User-Name"] span').text
    except:
        username = ""
    
    # Extract metrics
    metrics = {"reply":0, "retweet":0, "like":0}
    try:
        metric_elements = tweet.find_elements(By.CSS_SELECTOR, 'div[data-testid$="-count"]')
        if len(metric_elements) >= 3:
            metrics["reply"] = int(metric_elements[0].text.replace(",", "") or 0)
            metrics["retweet"] = int(metric_elements[1].text.replace(",", "") or 0)
            metrics["like"] = int(metric_elements[2].text.replace(",", "") or 0)
    except:
        pass

    # Extract hashtags & mentions
    hashtags = re.findall(r"#(\w+)", content)
    mentions = re.findall(r"@(\w+)", content)
    
    return {
        "username": username,
        "timestamp": timestamp,
        "content": content,
        "hashtags": hashtags,
        "mentions": mentions,
        "reply_count": metrics["reply"],
        "retweet_count": metrics["retweet"],
        "like_count": metrics["like"]
    }

def scrape_hashtag(hashtag):
    url = f"https://x.com/search?q=%23{hashtag}&f=live"
    driver.get(url)
    time.sleep(5 + random.uniform(1, 3))  # wait for page load
    reduce_text_size()  # reduce text after page load
    
    tweets_data = []
    while len(tweets_data) < MAX_TWEETS_PER_HASHTAG:
        tweet_elements = driver.find_elements(By.CSS_SELECTOR, 'article[role="article"]')
        for t in tweet_elements:
            tweet_info = parse_tweet_element(t)
            if tweet_info not in tweets_data:
                tweets_data.append(tweet_info)
        if not scroll_page():
            break
        if len(tweets_data) >= MAX_TWEETS_PER_HASHTAG:
            break

    print(f"Collected {len(tweets_data)} tweets for #{hashtag}")
    return tweets_data[:MAX_TWEETS_PER_HASHTAG]

# ---------------- Main ----------------
def main():
    all_tweets = []
    for tag in HASHTAGS:
        tag_tweets = scrape_hashtag(tag)
        all_tweets.extend(tag_tweets)
        time.sleep(random.uniform(2, 5))  # extra delay between hashtags

    if all_tweets:
        df = pd.DataFrame(all_tweets)
        df.drop_duplicates(subset=["content", "timestamp"], inplace=True)
        df.to_csv(CSV_FILE, index=False)
        df.to_parquet(PARQUET_FILE, index=False)
        print(f"Saved {len(df)} tweets to {CSV_FILE} and {PARQUET_FILE}")
    else:
        print("No tweets collected.")

    driver.quit()

if __name__ == "__main__":
    main()
