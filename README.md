# RemoteOK Job Scraper

A Python web scraper that extracts job listings from RemoteOK using BeautifulSoup and saves them to SQLite. It uses APScheduler to run periodically.

## Features

- Scrapes title, company, tags, posting date, and URL
- Saves to SQLite
- Runs hourly via APScheduler

## Installation

```bash
pip install -r requirements.txt
python3 remoteok_scraper.py
