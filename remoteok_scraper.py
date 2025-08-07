import requests
from bs4 import BeautifulSoup
import sqlite3
from datetime import datetime
from apscheduler.schedulers.blocking import BlockingScheduler

URL = "https://remoteok.com/remote-dev-jobs"
DB_NAME = "remoteok_jobs.db"

headers = {
    "User-Agent": "Mozilla/5.0"
}

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            company TEXT,
            tags TEXT,
            date_posted TEXT,
            url TEXT UNIQUE,
            scraped_at TEXT
        )
    ''')
    conn.commit()
    conn.close()

def scrape_remoteok():
    print(f"[{datetime.now().isoformat()}] Scraping RemoteOK...")
    response = requests.get(URL, headers=headers)
    if response.status_code != 200:
        print(f"Failed to fetch jobs: {response.status_code}")
        return

    soup = BeautifulSoup(response.text, "html.parser")
    rows = soup.find_all("tr", class_="job")
    count = 0

    for row in rows:
        try:
            anchor = row.find("a", href=True)
            title = row.find("h2").get_text(strip=True)
            company = row.find("h3").get_text(strip=True)
            tags = ", ".join([tag.get_text(strip=True) for tag in row.find_all("span", class_="tag")])
            date_posted = row.find("time")["datetime"]
            job_url = "https://remoteok.com" + anchor["href"]

            save_to_db(title, company, tags, date_posted, job_url)
            count += 1
        except Exception as e:
            print(f"Skipping job due to error: {e}")

    print(f"Scraped {count} jobs.\n")

def save_to_db(title, company, tags, date_posted, url):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    try:
        c.execute('''
            INSERT INTO jobs (title, company, tags, date_posted, url, scraped_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (title, company, tags, date_posted, url, datetime.now().isoformat()))
        conn.commit()
    except sqlite3.IntegrityError:
        # Duplicate
        pass
    finally:
        conn.close()

def start_scheduler():
    scheduler = BlockingScheduler()
    scheduler.add_job(scrape_remoteok, 'interval', hours=1)
    print("Scheduler started. Scraping every hour.")
    scheduler.start()

if __name__ == "__main__":
    init_db()
    scrape_remoteok()
    start_scheduler()
