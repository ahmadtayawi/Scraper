import sys
sys.stdout.reconfigure(encoding='utf-8')

import requests
from bs4 import BeautifulSoup
import csv
import pandas as pd

def extract(page):
    headers = {
        'User-Agent': (
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
            'AppleWebKit/537.36 (KHTML, like Gecko) '
            'Chrome/122.0.0.0 Safari/537.36'
        )
    }
    # Första sidan använder bas-URL; efterföljande sidor använder ?i= med page-1
    if page == 1:
        url = "https://www.academicwork.se/lediga-jobb"
    else:
        url = f"https://www.academicwork.se/lediga-jobb?i={page-1}"
    r = requests.get(url, headers=headers)
    soup = BeautifulSoup(r.content, "html.parser")
    return soup

def transform(soup):
    # Hämta jobbkort med en partiell matchning på klassnamnet.
    job_cards = soup.select("div[class*='grid auto-rows-min']")
    jobs = []
    for card in job_cards:
        # Hämta jobb-URL.
        a = card.find("a", href=True)
        if not a:
            continue
        job_url = a['href']
        if job_url.startswith("/"):
            job_url = "https://www.academicwork.se" + job_url

        # Extrahera titel från container med grid-area:title.
        title_elem = card.select_one("div[class*='grid-area:title'] h4")
        title = title_elem.get_text(strip=True) if title_elem else ""

        # Extrahera meta-information från container med grid-area:meta.
        location = ""
        job_type = ""
        listing_type = ""
        date_posted = ""
        meta_elem = card.select_one("div[class*='grid-area:meta']")
        if meta_elem:
            meta_groups = meta_elem.find_all("div", recursive=False)
            if meta_groups:
                meta_items = meta_groups[0].find_all("p")
                if len(meta_items) > 0:
                    location = meta_items[0].get_text(strip=True)
                if len(meta_items) > 1:
                    job_type = meta_items[1].get_text(strip=True)
                if len(meta_items) > 2:
                    listing_type = meta_items[2].get_text(strip=True)
            if len(meta_groups) > 1:
                p_date = meta_groups[1].find("p")
                if p_date:
                    date_posted = p_date.get_text(strip=True)

        # Hämta hela textinnehållet i kortet.
        full_text = card.get_text(separator=" ", strip=True)

        # Försök extrahera företag från titeln med en enkel heuristic.
        company = ""
        if " till " in title:
            company = title.split(" till ", 1)[1].strip()
        elif " to " in title:
            company = title.split(" to ", 1)[1].strip()

        # Försök hämta logotypen.
        logo_elem = card.select_one("div[class*='grid-area:logo'] img")
        logo_url = logo_elem["src"] if logo_elem and logo_elem.has_attr("src") else ""

        jobs.append({
            "full_text": full_text,
            "job_url": job_url,
            "title": title,
            "location": location,
            "job_type": job_type,
            "listing_type": listing_type,
            "date_posted": date_posted,
            "company": company,
            "company_logo": logo_url
        })
    return jobs

def transform_job_academic(job):
    # Transformera det skrapade jobbet till en strukturerad dictionary
    return {
        "id": job["job_url"],
        "site": "academicwork",
        "job_url": job["job_url"],
        "job_url_direct": job["job_url"],
        "title": job["title"],
        "company": job["company"],
        "location": job["location"],
        "date_posted": job["date_posted"],
        "job_type": job["job_type"],
        "salary_source": "",
        "interval": "",
        "min_amount": "",
        "max_amount": "",
        "currency": "",
        "is_remote": False,
        "job_level": "",
        "job_function": "",
        "listing_type": job["listing_type"],
        "emails": "",
        "description": job["full_text"],
        "company_industry": "",
        "company_url": "",
        "company_logo": job["company_logo"],
        "company_url_direct": "",
        "company_addresses": "",
        "company_num_employees": "",
        "company_revenue": "",
        "company_description": "",
        "search_term": ""
    }

# Lista med nyckelord som definierar relevanta jobb.
RELEVANT_KEYWORDS = ["sommarjobb", "lia", "praktik", "deltid", "internship"]

def is_relevant_job(job):
    text = (job.get("title", "") + " " + job.get("full_text", "")).lower()
    return any(keyword in text for keyword in RELEVANT_KEYWORDS)

all_jobs = []
page = 1
while True:
    soup = extract(page)
    jobs = transform(soup)
    if not jobs:
        break
    # Filtrera ut endast relevanta jobb.
    relevant_jobs = [job for job in jobs if is_relevant_job(job)]
    all_jobs.extend(relevant_jobs)
    page += 1

# Transformera varje jobb till den strukturerade form som krävs.
structured_jobs = [transform_job_academic(job) for job in all_jobs]

# Skapa en DataFrame och ta bort dubbletter baserat på 'job_url'
df = pd.DataFrame(structured_jobs)
df.drop_duplicates(subset=["job_url"], inplace=True)

# Definiera den önskade kolumnordningen.
columns_order = [
    "id", "site", "job_url", "job_url_direct", "title", "company", "location",
    "date_posted", "job_type", "salary_source", "interval", "min_amount",
    "max_amount", "currency", "is_remote", "job_level", "job_function",
    "listing_type", "emails", "description", "company_industry", "company_url",
    "company_logo", "company_url_direct", "company_addresses", "company_num_employees",
    "company_revenue", "company_description", "search_term"
]

# Se till att alla önskade kolumner finns.
for col in columns_order:
    if col not in df.columns:
        df[col] = ""

df = df[columns_order]

# Exportera de strukturerade, relevanta jobben till CSV.
df.to_csv(
    "academicwork_jobs.csv",
    quoting=csv.QUOTE_ALL,
    quotechar='"',
    escapechar="\\",
    index=False,
    encoding="utf-8-sig"
)

print(f"Saved {len(df)} unique relevant jobs to CSV")
