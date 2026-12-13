# Pathology Lab Report Generator — Frontend

Vanilla HTML, CSS and JavaScript frontend for the FastAPI backend.

## Run it

1. Start the backend on `http://127.0.0.1:8000`.
2. In a terminal, open this folder and run:

```bash
python -m http.server 5500
```

3. Open `http://127.0.0.1:5500`.

The backend's default CORS configuration already allows localhost and 127.0.0.1 on port 5500.

## Included screens

- Overview dashboard
- Report templates list
- JSON template editor
- Dynamic report creation form
- Generated reports archive
- Laboratory profile and logo upload
- PDF preview and download

## Notes

- This frontend expects the API paths implemented in the companion backend.
- Data is stored in backend memory, not browser storage.
- Logo is sent as a data URI in laboratory settings; keep it under 1 MB.
- The frontend does not determine diagnoses. Reference ranges and results must be reviewed by qualified laboratory staff.
