# CourseBridge AI
Independent student prototype inspired by Metropolia's published work on curriculum and Moodle AI tools. No affiliation or live institutional integration is claimed.

## Run locally
Python 3.10+:
```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export GEMINI_API_KEY=your_key
flask --app app run
```
Open http://127.0.0.1:5000. Without a key, workload calculation works and AI analysis is explicitly disabled. React is loaded from a CDN. The default model is configurable via GEMINI_MODEL.

## Tests
`python -m pytest`

## Design
Flask REST endpoint, React UI, Gemini structured JSON, exact evidence quote validation. Workload uses manually entered estimates and a 27 hours/ECTS assumption. Missing evidence does not prove missing teaching. AI output needs human review.

## Research inspiration
- https://aclanthology.org/2024.nlp4dh-1.53.pdf
- https://aclanthology.org/2025.bea-1.76.pdf

## Limitations / next steps
Synthetic data only; no Moodle/Peppi integration. Live model behavior not yet validated. Add multi-source evidence validation, benchmark, screenshots, authentication/rate limits before public AI deployment. Never upload confidential course materials or personal data.
