# Task 1 - Step 1: Sitemap Scraper
import requests
import json
import time
import os
from bs4 import BeautifulSoup
from xml.etree import ElementTree

SITEMAP_URL = "https://support.brilliantdirectories.com/support/sitemap.xml"
HEADERS = {"User-Agent": "BrightServe-Bot/1.0 - Student Project"}
CHECKPOINT_FILE = "data/checkpoint.json"
ARTICLES_FILE = "data/articles.json"
BATCH_SIZE = 20

def get_urls_from_sitemap():
    print("Sitemap downloading...")
    r = requests.get(SITEMAP_URL, headers=HEADERS, timeout=30)
    r.raise_for_status()
    root = ElementTree.fromstring(r.content)
    ns = {'ns': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
    urls = []
    for url in root.findall('ns:url', ns):
        loc = url.find('ns:loc', ns).text
        lastmod = url.find('ns:lastmod', ns)
        urls.append({"url": loc, "lastmod": lastmod.text if lastmod is not None else ""})
    print(f"Total URLs found: {len(urls)}")
    return urls

def scrape_one_article(url):
    try:
        r = requests.get(url, headers=HEADERS, timeout=20)
        if r.status_code != 200:
            return None
        soup = BeautifulSoup(r.text, 'html.parser')
        title = soup.find('h1')
        title = title.get_text(strip=True) if title else "No Title"
        content_div = soup.find('div', class_='article-body') or soup.find('article') or soup.find('main') or soup.find('body')
        text = content_div.get_text(separator="\n", strip=True) if content_div else ""
        images = []
        for img in soup.find_all('img'):
            src = img.get('src', '')
            alt = img.get('alt', '')
            if src and 'logo' not in src.lower():
                images.append({"src": src, "alt": alt})
        return {"url": url, "title": title, "text": text[:8000], "images": images[:10]}
    except Exception as e:
        print(f"  Failed {url}: {e}")
        return None

def main():
    os.makedirs("data", exist_ok=True)
    done_urls = set()
    if os.path.exists(CHECKPOINT_FILE):
        with open(CHECKPOINT_FILE) as f:
            done_urls = set(json.load(f))
        print(f"Resuming... Already done: {len(done_urls)}")
    urls = get_urls_from_sitemap()
    article_urls = [u for u in urls if '/support/' in u['url'] and u['url'].count('/') > 4]
    print(f"Article URLs: {len(article_urls)}")
    all_articles = []
    if os.path.exists(ARTICLES_FILE):
        with open(ARTICLES_FILE) as f:
            all_articles = json.load(f)
    count = 0
    for item in article_urls:
        url = item['url']
        if url in done_urls:
            continue
        print(f"Scraping [{count+1}]: {url}")
        data = scrape_one_article(url)
        if data:
            data['lastmod'] = item['lastmod']
            all_articles.append(data)
            done_urls.add(url)
        time.sleep(1)
        count += 1
        if count % BATCH_SIZE == 0:
            with open(CHECKPOINT_FILE, 'w') as f:
                json.dump(list(done_urls), f)
            with open(ARTICLES_FILE, 'w') as f:
                json.dump(all_articles, f, indent=2)
            print(f"--- Checkpoint saved: {len(all_articles)} articles ---")
    with open(CHECKPOINT_FILE, 'w') as f:
        json.dump(list(done_urls), f)
    with open(ARTICLES_FILE, 'w') as f:
        json.dump(all_articles, f, indent=2)
    print(f"DONE! Total articles: {len(all_articles)}")

if __name__ == "__main__":
    main()