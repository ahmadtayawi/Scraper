from flask import Flask, jsonify
from flask_cors import CORS
import csv
from jobspy import scrape_jobs


SEARCH_TERM = "Internship"

def transform_job(job):
    # Kombinera sökordet med det ursprungliga ID:t
    new_id = f"{SEARCH_TERM}-{job.get('id', '')}"
    return {
        "relevance": job.get("relevance", 1),
        "id": new_id,  # ID:t innehåller nu sökordet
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


app = Flask(__name__)
CORS(app)  # Aktivera CORS

# Hämta jobb från Indeed
jobs = scrape_jobs(
    site_name=["indeed"],
    search_term="Internship",
    location="Sweden",
    results_wanted=1000,
    hours_old=500,
    country_indeed='Sweden',
)

@app.route('/api/ijobs', methods=['GET'])
def get_jobs():
    # Omvandla DataFrame till lista med dictionaries
    raw_data = jobs.to_dict(orient="records")
    # Transformera varje jobb till API-formatet
    transformed_data = [transform_job(job) for job in raw_data]
    return jsonify(transformed_data)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
#http://localhost:5000/api/jobs