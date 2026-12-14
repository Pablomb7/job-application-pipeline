# jobpipe — a human-in-the-loop job application pipeline

[![CI](https://github.com/Pablomb7/job-application-pipeline/actions/workflows/ci.yml/badge.svg)](https://github.com/Pablomb7/job-application-pipeline/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

`jobpipe` reads job offers, scores each one honestly against a candidate profile, explains
the gaps, drafts a tailored cover letter and keeps track of every application.
**A person reviews and sends every application**: the pipeline prepares and proposes, it
never applies on its own.

## The problem

Applying well is slow. For every offer you read the description, check which requirements
you meet, decide whether it is worth it, rewrite a letter and remember where you applied.
Done by hand this does not scale, and the usual shortcut (one generic CV sent everywhere)
gets poor results. Automated "apply to everything" tools go the other way and send
applications that overstate the candidate.

`jobpipe` sits in between:

| | Manual process | Mass-apply bots | jobpipe |
|---|---|---|---|
| Screening offers | read every one | none | ranked shortlist with reasons |
| Honesty about gaps | depends on the day | none | every missing skill is listed |
| Tailored letter | written from scratch | generic | drafted from the profile, checked, then reviewed |
| Who sends | the candidate | the bot | the candidate |
| Tracking | spreadsheet, if any | none | SQLite tracker with statuses |

### How success is measured

The project tracks three KPIs from the tracker database, so the comparison with the manual
baseline uses real numbers rather than estimates:

- **Time per application**: minutes from finding an offer to a reviewed draft.
- **Shortlist precision**: share of offers scored "strong" that the candidate decides to apply to.
- **Response rate**: share of sent applications that get an answer or an interview.

## How it works

```mermaid
flowchart LR
    A[Offers<br/>JSON files] --> B[extract<br/>skills, seniority,<br/>mode, languages]
    P[Profile<br/>YAML, git-ignored] --> C
    B --> C[matching<br/>weighted score<br/>+ reasons]
    C --> D{Candidate<br/>reviews}
    D -->|approve| E[generate<br/>letter draft<br/>+ honesty check]
    E --> F[tracker<br/>SQLite]
    D -->|discard| F
```

| Module | Stage | What it does |
|---|---|---|
| `io.py` | load | Reads the YAML profile and JSON offers; rejects duplicate ids. |
| `extract.py` | extract | Rule-based extraction of skills (word-boundary aware, so `R` ≠ "reporting" and `C++` works), seniority, work mode and languages, in English and Spanish. |
| `matching.py` | score | Weighted score: skills 60 % (weighted by honest skill level), seniority 20 %, work mode 10 %, languages 10 %. Returns matched and missing skills and notes. |
| `generate.py` | draft | Jinja2 cover-letter template filled only with profile facts. `check_document` blocks forbidden phrases and any skill not in the profile. |
| `tracker.py` | track | SQLite record of applications: proposed → approved → sent → interview / rejected / offer. |
| `cli.py` | CLI | `jobpipe rank`, `jobpipe letter`, `jobpipe track`. |

### Design choices

- **Personal data is separate from code.** The profile is a YAML file outside the package
  (`profile.yaml` is git-ignored); the engine is the same for everyone.
- **Honesty by construction.** Missing skills are always reported, basic-level skills are
  flagged, and a draft that mentions a skill the candidate does not have is rejected.
- **Transparent before clever.** Extraction is rule-based and fully tested; an LLM step can
  be added later behind the same interface without changing the rest of the pipeline.
- **Free to run.** Standard library plus three small dependencies (pydantic, PyYAML, Jinja2).

## Quick start

```bash
git clone https://github.com/Pablomb7/job-application-pipeline.git
cd job-application-pipeline
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# rank the example offers against the example profile
jobpipe rank --profile examples/profile.example.yaml --offers examples/offers --explain

# draft a letter for one offer
jobpipe letter --profile examples/profile.example.yaml --offers examples/offers --id nova-ds-02

# track applications
jobpipe rank --profile examples/profile.example.yaml --offers examples/offers --db applications.db
jobpipe track --db applications.db --set nova-ds-02 approved
```

Example output of `jobpipe rank --explain`:

```text
score  verdict   company                 title
 90.4  strong    Acme Insurance          Junior Data Analyst
                 note: 'power bi' is only at a basic level: say so honestly if asked.
 82.0  strong    Nova Energy             Data Scientist Intern (Prácticas)
                 missing: forecasting
 48.0  possible  Pixel Consulting        BI Consultant
                 missing: bigquery, looker, tableau
 26.0  weak      Orbit Bank              Senior Data Engineer
                 missing: airflow, kubernetes, scala, snowflake
                 note: Offer asks for a senior profile.
                 note: Language not in profile: german.
```

To use it yourself, copy `examples/profile.example.yaml` to `profile.yaml` and fill in your
own data, then put offers as JSON files in a folder.

## Project structure

```text
job-application-pipeline/
├── src/jobpipe/          # the package
│   ├── models.py         # pydantic models: Profile, Offer, Requirements, Match
│   ├── io.py             # load profile and offers
│   ├── extract.py        # offer text -> structured requirements
│   ├── matching.py       # weighted, explained scoring
│   ├── generate.py       # cover-letter draft + honesty check
│   ├── tracker.py        # SQLite application tracker
│   ├── cli.py            # command-line interface
│   └── templates/        # Jinja2 templates
├── tests/                # pytest suite
├── examples/             # fictional profile and offers
├── docs/roadmap.md       # next steps
└── .github/workflows/    # CI: lint + tests on every push
```

## Development

```bash
ruff check .          # lint
pytest --cov=jobpipe  # tests with coverage
```

## Roadmap

See [docs/roadmap.md](docs/roadmap.md): source connectors (LinkedIn, InfoJobs, Himalayas),
a local approval dashboard and CV tailoring.

## License

MIT. Author: [Pablo Micó Blesa](https://www.linkedin.com/in/pablo-mico-blesa/).
