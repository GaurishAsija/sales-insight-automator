# Sales Insight Automator

Sales Insight Automator is a full stack application that accepts a sales file, calculates core sales metrics, asks Google Gemini to turn those metrics into an executive summary, and emails the summary to a recipient.

## Project Overview

The project consists of:

- A FastAPI backend for file upload, parsing, AI summary generation, email delivery, and security checks
- A React single-page frontend for file submission and result display
- Docker and Docker Compose configuration for local development and deployment

## Architecture Diagram

```text
+------------------+        POST /analyze         +----------------------+
| React Frontend   | ---------------------------> | FastAPI Backend      |
| App.jsx          |                              | main.py              |
+------------------+                              +----------+-----------+
                                                             |
                                                             v
                                                  +----------+-----------+
                                                  | parser.py            |
                                                  | pandas metrics       |
                                                  +----------+-----------+
                                                             |
                            +--------------------------------+-------------------------------+
                            |                                                                |
                            v                                                                v
                  +---------+----------+                                         +-----------+---------+
                  | ai_service.py      |                                         | email_service.py    |
                  | Google Gemini API  |                                         | SMTP email sender   |
                  +--------------------+                                         +---------------------+
```

## Setup

### Prerequisites

- Docker
- Docker Compose
- A Google Gemini API key
- SMTP credentials for outbound email

### Environment Variables

Create a `.env` file in the project root. Example values:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
EMAIL_USER=your_email@example.com
EMAIL_PASS=your_email_password_or_app_password
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
CORS_ORIGINS=http://localhost:3000
MAX_FILE_SIZE_BYTES=5242880
RATE_LIMIT_REQUESTS=10
RATE_LIMIT_WINDOW_SECONDS=60
```

Variable reference:

- `GEMINI_API_KEY`: required for executive summary generation
- `GEMINI_MODEL`: optional Gemini model name
- `EMAIL_USER`: SMTP username / sender address
- `EMAIL_PASS`: SMTP password or app password
- `SMTP_HOST`: SMTP server hostname
- `SMTP_PORT`: SMTP server port
- `CORS_ORIGINS`: allowed frontend origins
- `MAX_FILE_SIZE_BYTES`: maximum upload size in bytes
- `RATE_LIMIT_REQUESTS`: number of allowed requests per client in the window
- `RATE_LIMIT_WINDOW_SECONDS`: rate-limit window size

## Running Locally

Use Docker Compose from the project root:

```bash
docker compose up --build
```

Services:

- Backend: `http://localhost:8000`
- Frontend: `http://localhost:3000`

To stop the stack:

```bash
docker compose down
```

End-to-end flow:

1. Open `http://localhost:3000`
2. Upload a `.csv` or `.xlsx` file
3. Enter a recipient email address
4. Submit the form to call `POST /analyze`
5. The backend parses the file, generates a Gemini summary, and sends it by email

## API Documentation

FastAPI automatically exposes interactive Swagger documentation at:

- `http://localhost:8000/docs`
- `http://localhost:8000/redoc`

Primary endpoint:

`POST /analyze`

Form fields:

- `file`: required, `.csv` or `.xlsx`
- `email`: required, valid email address

Example response:

```json
{
  "file_name": "sales.xlsx",
  "parsed_data": "Total Revenue: 100000.00\nTotal Units Sold: 4200.00\nTop Region: West",
  "executive_summary": "Quarterly Sales Report Summary: ...",
  "email_status": "Email sent successfully to user@example.com."
}
```

## Security Measures

The backend includes simple built-in protections:

- File extension validation for `.csv` and `.xlsx`
- Maximum file size enforcement
- Email format validation
- Basic in-memory rate limiting per client IP

Current limitations:

- Rate limiting is process-local and resets on restart
- File validation is extension-based, not deep MIME inspection

## Deployment Instructions

### Container Deployment

1. Build the images:

```bash
docker compose build
```

2. Provide production environment variables in `.env`.

3. Start the services:

```bash
docker compose up -d
```

4. Put a reverse proxy such as Nginx, Traefik, or a cloud load balancer in front of the backend and frontend for TLS termination and routing.

### Production Notes

- Use an app-specific SMTP password instead of a normal mailbox password
- Restrict `CORS_ORIGINS` to your real frontend domain
- Store secrets in your deployment platform's secret manager
- Replace the in-memory rate limiter with Redis or an API gateway limiter if you need multi-instance scaling
