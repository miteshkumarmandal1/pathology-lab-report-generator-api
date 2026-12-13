# Pathology Lab Report Generator API

A template-driven REST API for creating and managing pathology laboratory reports and generating printable PDF reports. Built with **Python, FastAPI, Pydantic, and ReportLab**.

The backend is designed to work with a lightweight browser-based frontend. Report layouts and test fields are defined using JSON templates, allowing different investigation types to share the same report-generation workflow.

> **Project status:** Initial backend prototype. It currently uses in-memory repositories and is intended for local development and demonstration. It is not production-ready for storing real patient information.

## Features

- **JSON-driven report templates** — define report types, sections, fields, units, options, and reference-range display metadata.
- **Starter templates** — includes sample templates for Complete Blood Count (CBC), blood sugar, and malaria parasite examination.
- **Template management API** — create, read, update, list, and delete report templates.
- **Patient and report creation** — create reports using a selected template and patient details.
- **Input validation** — validates required fields, numeric values, boolean values, select options, and unknown result fields.
- **PDF report generation** — generates downloadable/previewable A4 PDF reports using ReportLab.
- **Laboratory branding settings** — supports laboratory name, address, contact information, registration number, logo data URI, footer note, and signatory details.
- **Historical report snapshots** — stores the template and laboratory settings used when a report is created, so later template or settings changes do not alter the stored report snapshot.
- **Interactive API documentation** — FastAPI Swagger UI and ReDoc.

## Technology stack

| Component | Technology |
|---|---|
| Language | Python |
| API framework | FastAPI |
| Data validation | Pydantic |
| Configuration | pydantic-settings |
| ASGI server | Uvicorn |
| PDF generation | ReportLab |
| Current storage | In-memory repositories |
| Template format | JSON |

## Project structure

```text
pathology-lab-report-generator-api/
├── app/
│   ├── api/
│   │   └── routes.py
│   ├── core/
│   │   ├── config.py
│   │   └── dependencies.py
│   ├── models/
│   │   └── domain.py
│   ├── repositories/
│   │   ├── base.py
│   │   └── memory.py
│   ├── schemas/
│   │   ├── report.py
│   │   ├── settings.py
│   │   └── template.py
│   ├── seed_templates/
│   │   ├── blood_sugar.json
│   │   ├── cbc.json
│   │   └── malaria.json
│   ├── services/
│   │   ├── pdf_service.py
│   │   ├── report_service.py
│   │   └── template_service.py
│   └── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Requirements

- Python 3.10 or newer
- pip
- Git (for version control and GitHub upload)

## Run locally

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/pathology-lab-report-generator-api.git
cd pathology-lab-report-generator-api
```

Replace `YOUR_USERNAME` with your GitHub username.

### 2. Create a virtual environment

**Windows PowerShell:**

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, you can use Command Prompt instead:

```cmd
venv\Scripts\activate.bat
```

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

ReportLab is used for PDF generation. This avoids the native GTK/Pango dependency setup that WeasyPrint can require on Windows.

### 4. Start the API

Run this command from the repository root (the directory containing the `app` folder):

```bash
uvicorn app.main:app --reload
```

The API will be available at:

- Base URL: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
- Health check: `http://127.0.0.1:8000/api/v1/health`

To stop the server, press `Ctrl + C`.

## API endpoints

All application endpoints are currently prefixed with `/api/v1`.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Check API health |
| GET | `/templates` | List report templates |
| GET | `/templates?active_only=true` | List active templates only |
| GET | `/templates/{template_id}` | Get one template |
| POST | `/templates` | Create a template |
| PUT | `/templates/{template_id}` | Update a template |
| DELETE | `/templates/{template_id}` | Delete a template |
| GET | `/reports` | List generated reports |
| POST | `/reports` | Create a report |
| GET | `/reports/{report_id}` | Get one report |
| GET | `/reports/{report_id}/pdf` | Generate and return a PDF |
| GET | `/settings` | Get laboratory settings |
| PUT | `/settings` | Update laboratory settings |

Use the Swagger UI at `/docs` to inspect request schemas and try the endpoints interactively.

## Example workflow

1. Start the API.
2. Retrieve available templates using `GET /api/v1/templates`.
3. Select a template such as `cbc`, `blood_sugar`, or `malaria`.
4. Submit patient details and result values to `POST /api/v1/reports`.
5. Read the returned `report_id`.
6. Request `GET /api/v1/reports/{report_id}/pdf` to view or download the generated PDF.

### Example: create a report

The following is an illustrative request for the included blood sugar template. The field names must match the selected template's JSON field IDs.

```json
{
  "template_id": "blood_sugar",
  "patient": {
    "name": "Sample Patient",
    "age": "35 years",
    "sex": "Male",
    "patient_id": "PAT-0001",
    "referring_doctor": "Dr. Sample"
  },
  "results": {
    "fasting_glucose": 92,
    "post_prandial_glucose": 128,
    "random_glucose": 105
  },
  "sample_type": "Blood",
  "verified_by": "Authorized Lab Personnel",
  "remarks": ""
}
```

Send the request to:

```text
POST http://127.0.0.1:8000/api/v1/reports
Content-Type: application/json
```

The API response includes a `report_id`. Use that ID in the PDF endpoint:

```text
GET http://127.0.0.1:8000/api/v1/reports/{report_id}/pdf
```

## Creating a custom report template

Templates are JSON objects. A template includes:

- `template_id`: unique identifier used by the API.
- `name`: display name.
- `category`: for example, Hematology or Biochemistry.
- `description`: short description.
- `version`: template version.
- `active`: whether the template can be used to create reports.
- `sections`: one or more report sections, each containing fields.

Supported field types in the current backend:

- `number`
- `text`
- `textarea`
- `boolean`
- `select`

Example field:

```json
{
  "id": "fasting_glucose",
  "label": "Fasting Blood Glucose",
  "type": "number",
  "unit": "mg/dL",
  "required": true,
  "reference_range": {
    "min": 70,
    "max": 99,
    "text": "70-99 mg/dL"
  },
  "method": "GOD-POD"
}
```

For a `select` field, provide an `options` array. Field IDs must be unique within the template. Refer to the JSON files in `app/seed_templates/` for complete examples.

New JSON files placed in `app/seed_templates/` are loaded when the application starts. Templates created or updated through the API are stored in memory and are not automatically written back to those JSON files.

## Frontend

This repository contains the **backend API only**. The browser frontend is maintained separately.

The frontend should be configured to use this API base URL during local development:

```text
http://127.0.0.1:8000/api/v1
```

The backend's default CORS configuration permits the frontend development origins `http://127.0.0.1:5500` and `http://localhost:5500`.

## Current limitations

- **In-memory storage:** reports, templates changed through the API, and laboratory settings are lost when the backend process restarts.
- **No authentication or authorization:** endpoints are not protected by user accounts or roles.
- **No database integration:** repository interfaces exist, but the active implementation is in-memory.
- **No production deployment configuration:** HTTPS, secrets management, audit logging, backups, and deployment hardening still need to be implemented.
- **Clinical configuration requires review:** sample templates and displayed reference information are examples. Each laboratory must configure and verify its own methods, units, reference intervals, and report wording with qualified personnel.

## Important medical and privacy notice

This software is a report-generation prototype, not a diagnostic system. It does not diagnose patients or independently verify the clinical correctness of entered results. All patient details, test results, units, methods, reference intervals, and final reports must be reviewed and authorized by appropriately qualified laboratory personnel.

Do not use this prototype with real patient-identifiable information until appropriate authentication, access controls, secure storage, encryption, audit trails, backups, and applicable legal/regulatory requirements have been addressed.

## Roadmap

Potential future improvements:

- Persistent database storage (for example, PostgreSQL).
- Authentication and role-based access control.
- Report editing, cancellation, and audit history.
- Configurable age-/sex-specific reference intervals.
- More robust template management and versioning.
- Automated backend tests and CI workflow.
- Production deployment configuration and monitoring.

## Contributing

Issues and pull requests are welcome. For substantial changes, open an issue first to discuss the proposed implementation.

When contributing, please avoid committing secrets, environment files, virtual environments, generated patient reports, or real patient information.

## License

No license has been assigned yet. Add a `LICENSE` file before describing this project as open source. If you intend to allow reuse under the MIT License, add the standard MIT license text and update this section accordingly.
