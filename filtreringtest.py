import csv
import pandas as pd
from jobspy import scrape_jobs
from flask import Flask, jsonify

app = Flask(__name__)

# 1) Söktermer du vill använda mot Indeed
SEARCH_TERMS = [
    '"internship" -taxi',
    '"summer job"  student -taxi',
    '"sommarjobb"  student -taxi',
    '"part time" student -warehouse -cashier -cleaning -taxi',
    '"LIA praktik" -taxi',
    '"deltidsjobb" student   -restaurang -taxi',
    '"deltidsjobb" studerar -restaurang -taxi',
    '"deltidsjobb" pluggar -restaurang -taxi',
    '"summer job"  pluggar -taxi',
    '"sommarjobb"  studerar -taxi',
    '"sommarjobb " ingenjör -taxi',
    'sommarjobb ekonomi -taxi',
]


# 2) Alla relevanta ord/fraser på både svenska och engelska.
RELEVANT_TERMS = [
    "sommarjobb", "summer job",
    "deltid", "part time", "part-time",
    "praktik", "internship", "lia"
]

def is_relevant_job(title, description):
    """
    Returnerar True om åtminstone ett av RELEVANT_TERMS finns i titel eller beskrivning.
    Annars False.
    """
    text = f"{title.lower()} {description.lower()}"
    for term in RELEVANT_TERMS:
        if term in text:
            return True
    return False

def transform_job(job):
    new_id = f"{job.get('search_term', '')}-{job.get('id', '')}"
    return {
        "relevance": job.get("relevance", 1),
        "id": new_id,
        "external_id": None,
        "original_id": None,
        "label": "[]",
        "webpage_url": job.get("job_url", ""),
        "logo_url": job.get("company_logo", None),
        "headline": job.get("title", ""),
        "application_deadline": job.get("deadline", None),
        "number_of_vacancies": job.get("vacancies", 1),
        "description": {
            "text": job.get("description", ""),
            "text_formatted": job.get("description_formatted", job.get("description", ""))
        },
        "employment_type": {"concept_id": "", "label": "", "legacy_ams_taxonomy_id": ""},
        "salary_type": {"concept_id": "", "label": "", "legacy_ams_taxonomy_id": ""},
        "salary_description": None,
        "duration": {"concept_id": "", "label": "", "legacy_ams_taxonomy_id": ""},
        "working_hours_type": {"concept_id": "", "label": "", "legacy_ams_taxonomy_id": ""},
        "scope_of_work": {"min": 100, "max": 100},
        "access": None,
        "employer": {
            "phone_number": None,
            "email": None,
            "url": None,
            "organization_number": job.get("org_number", ""),
            "name": job.get("company", ""),
            "workplace": job.get("company", "")
        },
        "application_details": {
            "information": None,
            "reference": None,
            "email": None,
            "via_af": False,
            "url": job.get("application_url", ""),
            "other": None
        },
        "experience_required": job.get("experience_required", True),
        "access_to_own_car": False,
        "driving_license_required": False,
        "driving_license": None,
        "occupation": {"concept_id": "", "label": "", "legacy_ams_taxonomy_id": ""},
        "occupation_group": {"concept_id": "", "label": "", "legacy_ams_taxonomy_id": ""},
        "occupation_field": {"concept_id": "", "label": "", "legacy_ams_taxonomy_id": ""},
        "workplace_address": {
            "municipality": job.get("city", ""),
            "municipality_code": "",
            "municipality_concept_id": "",
            "region": job.get("region", ""),
            "region_code": "",
            "region_concept_id": "",
            "country": job.get("country", ""),
            "country_code": "",
            "country_concept_id": "",
            "street_address": job.get("street_address", ""),
            "postcode": job.get("postcode", ""),
            "city": job.get("city", ""),
            "coordinates": job.get("coordinates", [None, None])
        },
        "must_have": {"skills": [], "languages": [], "work_experiences": [], "education": [], "education_level": []},
        "nice_to_have": {"skills": [], "languages": [], "work_experiences": [], "education": [], "education_level": []},
        "application_contacts": [],
        "publication_date": job.get("date_posted", None),
        "last_publication_date": job.get("last_publication_date", None),
        "removed": False,
        "removed_date": None,
        "source_type": "VIA_ANNONSERA",
        "timestamp": job.get("timestamp", None)
    }

all_jobs = []
for term in SEARCH_TERMS:
    jobs = scrape_jobs(
        site_name=["indeed"],
        search_term=term,
        location="Sweden",
        results_wanted=1000,
        hours_old= 1000,
        country_indeed="Sweden"
    )
    print(f"Found {len(jobs)} jobs for '{term}'")
    jobs["search_term"] = term
    all_jobs.extend(jobs.to_dict(orient="records"))

# Skapa en DataFrame av alla hämtade jobb
all_jobs_df = pd.DataFrame(all_jobs)

# Filtrera fram endast jobb som innehåller minst ett relevant ord
filtered_df = all_jobs_df[
    all_jobs_df.apply(
        lambda row: is_relevant_job(
            row.get("title", ""),
            row.get("description", "")
        ), axis=1
    )
].copy()


# Ta bort dubbletter baserat på 'job_url'
filtered_df.drop_duplicates(subset=["job_url"], keep="first", inplace=True)

# Exportera de filtrerade jobben till CSV
filtered_df.to_csv(
    "jobss.csv",
    quoting=csv.QUOTE_ALL,
    quotechar='"',
    escapechar="\\",
    index=False,
    encoding='utf-8-sig'
)

print(f"Saved {len(filtered_df)} relevant jobs (deduplicated) to CSV")

# if __name__ == "__main__":
#     app.run(debug=True)
