import csv
import pandas as pd
from jobspy import scrape_jobs
from flask import Flask, jsonify

app = Flask(__name__)

SEARCH_TERMS = ["Internship", "deltidsjobb student", "Sommarjobb student", "sommarjobb ingenjör"]

def is_full_time(job):
    job_type = str(job.get("job_type", "")).lower()
    title = str(job.get("title", "")).lower()
    description = str(job.get("description", "")).lower()

    if "full-time" in job_type:
        return True
    if "heltid" in title or "heltid" in description:
        return True
    if "100%" in title or "100%" in description:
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
        hours_old=500,
        country_indeed="Sweden"
    )
    print(f"Found {len(jobs)} jobs for '{term}'")
    jobs["search_term"] = term
    all_jobs.extend(jobs.to_dict(orient="records"))

# Filtrera bort heltidstjänster
filtered_jobs = [job for job in all_jobs if not is_full_time(job)]

filtered_df = pd.DataFrame(filtered_jobs)
filtered_df.to_csv(
    "jobstest.csv",
    quoting=csv.QUOTE_ALL,
    quotechar='"',
    escapechar="\\",
    index=False,
    encoding='utf-8-sig'
)

print(f"Saved {len(filtered_df)} filtered jobs to CSV")

@app.route('/api/ijobstest', methods=['GET'])
def get_jobs():
    transformed_data = [transform_job(job) for job in filtered_jobs]
    return jsonify(transformed_data)

if __name__ == "__main__":
    app.run(debug=True)
