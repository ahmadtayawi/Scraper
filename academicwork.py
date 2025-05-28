from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import pandas as pd, json

def scrape_liu():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto("https://exjobb.liu.se/sv-SE/", wait_until="networkidle")
        html = page.content()
        browser.close()

    soup = BeautifulSoup(html, "html.parser")
    rows = soup.select("tr[data-entity='crc57_exjob']")

    jobs = []
    for row in rows:
        job_id = row.get("data-id", "")
        title = row.get("data-name", "")
        job_url = f"https://exjobb.liu.se/sv-SE/#/exjobb/{job_id}"

        org = row.select_one("td[data-attribute='crc57_organisation']")
        company = org.get_text(strip=True) if org else ""

        cat = row.select_one("td[data-attribute='crc57_subjectcategory_id']")
        category = ""
        if cat and cat.has_attr("data-value"):
            try:
                category = json.loads(cat["data-value"]).get("Name", "")
            except:
                pass

        date = row.select_one("td[data-attribute='crc57_lastapplicationdate'] time")
        deadline = date["datetime"] if date and date.has_attr("datetime") else ""

        jobs.append({
            "id": job_url,
            "site": "liu_exjobb",
            "job_url": job_url,
            "job_url_direct": job_url,
            "title": title,
            "company": company,
            "location": "",
            "date_posted": "",
            "job_type": "Examensarbete",
            "salary_source": "",
            "interval": "",
            "min_amount": "",
            "max_amount": "",
            "currency": "",
            "is_remote": False,
            "job_level": "",
            "job_function": category,
            "listing_type": "",
            "emails": "",
            "description": f"{title} {company} {category} {deadline}",
            "company_industry": "",
            "company_url": "",
            "company_logo": "",
            "company_url_direct": "",
            "company_addresses": "",
            "company_num_employees": "",
            "company_revenue": "",
            "company_description": "",
            "search_term": ""
        })

    return pd.DataFrame(jobs)

df = scrape_liu()

# Export
df.to_csv("liu_exjobb.csv", index=False, quoting=1, encoding="utf-8-sig")
print(f"✅ Sparade {len(df)} exjobb till liu_exjobb.csv")
