import csv
import pandas as pd
from jobspy import scrape_jobs

# 1) Avancerade söksträngar med Indeed-logik
SEARCH_QUERIES = [
    '("sommarjobb" OR "summer job") student',
    '("deltid" OR "part time" OR "part-time") student',
    '("internship" OR "intern" OR "trainee") student',
    '("praktik" OR "praktikplats") student',
    '("lia" OR "LIA") student'
]

all_jobs = []

# 2) Loopar över varje sökterm och hämtar upp till 1000 jobb per sökning
for query in SEARCH_QUERIES:
    jobs = scrape_jobs(
        site_name=["indeed"],
        search_term=query,
        location="Sweden",
        results_wanted=1000,
        hours_old=500,
        country_indeed="Sweden"
    )
    all_jobs.extend(jobs.to_dict(orient="records"))

# 3) Skapa en DataFrame av alla hämtade jobb
df = pd.DataFrame(all_jobs)
print(f"Found {len(df)} total jobs using advanced queries.")

# 4) Ta bort dubletter baserat på 'job_url' (ändra till en annan kolumn om nödvändigt)
df.drop_duplicates(subset=["job_url"], inplace=True)
print(f"After deduplication: {len(df)} unique jobs remain.")

# 5) Spara de unika jobben till CSV
df.to_csv(
    "student_jobs.csv",
    quoting=csv.QUOTE_ALL,
    quotechar='"',
    escapechar="\\",
    index=False,
    encoding="utf-8-sig"
)
