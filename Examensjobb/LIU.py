# pip install playwright
# playwright install

from playwright.sync_api import sync_playwright, TimeoutError
from bs4 import BeautifulSoup
import pandas as pd, json, csv

OUT_CSV = "liu_exjobb.csv"
START_URL = "https://exjobb.liu.se/sv-SE/"

def extract_rows(page_html: str):
    """Parsa en sidas HTML och returnera lista av jobbdikter."""
    soup = BeautifulSoup(page_html, "html.parser")
    rows = soup.select("tr[data-entity='crc57_exjob']")
    jobs = []

    for row in rows:
        jid   = row.get("data-id", "")
        title = row.get("data-name", "")
        url   = f"https://exjobb.liu.se/sv-SE/details/?id={jid}"

        org_td = row.select_one("td[data-attribute='crc57_organisation']")
        company = org_td.text.strip() if org_td else ""

        cat_td = row.select_one("td[data-attribute='crc57_subjectcategory_id']")
        category = ""
        if cat_td and cat_td.has_attr("data-value"):
            try:
                category = json.loads(cat_td["data-value"]).get("Name", "")
            except json.JSONDecodeError:
                pass

        date_td = row.select_one("td[data-attribute='crc57_lastapplicationdate'] time")
        deadline = date_td["datetime"] if date_td and date_td.has_attr("datetime") else ""

        jobs.append({
            "id": url,
            "site": "liu_exjobb",
            "job_url": url,
            "job_url_direct": url,
            "title": title,
            "company": company,
            "location": "Linköping",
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

    return jobs


def scrape_all():
    all_jobs = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(START_URL, wait_until="networkidle")

        while True:
            # samla data från aktuell sida
            all_jobs.extend(extract_rows(page.content()))
            print(f"Hämtade {len(all_jobs)} totalt …")

            # kolla om nästa knapp finns och är aktiv
            next_button = page.query_selector(".view-pagination li:last-child a")

            # Om knappen inte finns eller är inaktiv, bryt
            if not next_button:
                break
            parent_li = next_button.evaluate_handle("el => el.closest('li')")
            is_disabled = parent_li.evaluate("el => el.classList.contains('disabled') || el.getAttribute('aria-disabled') === 'true'")
            if is_disabled:
                break

            # Spara id för att vänta på förändring
            current_first_id = page.query_selector("tr[data-entity='crc57_exjob']").get_attribute("data-id")

            # Klicka och vänta på att datan laddas om
            next_button.click()
            try:
                page.wait_for_function(
                    """firstId => {
                        const first = document.querySelector('tr[data-entity="crc57_exjob"]');
                        return first && first.dataset.id !== firstId;
                    }""",
                    timeout=10000,
                    arg=current_first_id
                )
            except TimeoutError:
                print("⚠️ Timeout vid sidbyte – bryter.")
                break


    # DataFrame och export
    df = pd.DataFrame(all_jobs).drop_duplicates(subset=["job_url"])
    df.to_csv(OUT_CSV, index=False, quoting=csv.QUOTE_ALL, encoding="utf-8-sig")
    print(f"Sparade {len(df)} exjobb till {OUT_CSV}")

if __name__ == "__main__":
    scrape_all()
