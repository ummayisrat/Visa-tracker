# Trip Zone Visa Tracker

A web application for tracking visa applications at a travel agency. It replaces manual notes and spreadsheets with one place to manage clients, documents, deadlines and application status.

Built by a visa processing officer, based on real day-to-day work in the industry.

## Features

- **Staff login** with a protected dashboard
- **Client management:** add, edit, delete and search by name, phone or passport number
- **Visa status pipeline:** Document Collected, Submitted, Biometric, Processing, Approved, Rejected
- **Status summary** showing how many files are in each stage
- **Passport expiry alert:** expiry dates within 6 months are highlighted in red
- **Document checklist** for each client (passport copy, photo, NID, bank statement, application form)
- **Client tracking link:** a private link where a client can see only their name, country and visa status, with no passport or phone details
- **Branded interface** with a welcome animation and watermark background
## Screenshots

All screenshots use fake demo data.

### Login
![Login page](screenshots/login.png)

### Client list with status summary and passport expiry alert
![Client list](screenshots/clients.png)

### Document checklist
![Document checklist](screenshots/documents.png)

### Client tracking page
![Tracking page](screenshots/tracking.png)

## Tech Stack

- Python 3
- Flask
- SQLite
- HTML and CSS (Jinja2 templates)

## How to Run Locally

1. Clone the repository and open the folder.
2. Create and activate a virtual environment:

```
python -m venv venv
venv\Scripts\activate
```

3. Install Flask:

```
pip install flask
```

4. Create a file named `config.py` next to `app.py` with your own login details:

```python
USERNAME = "admin"
PASSWORD = "choose-your-own-password"
SECRET_KEY = "choose-a-long-random-string"
```

5. Start the app:

```
python app.py
```

6. Open `http://127.0.0.1:5000` in your browser.

The database file is created automatically on first run.

## Privacy and Security

- Login details are stored in a separate config.py file.
- The database (`database.db`) holds client data and is excluded from this repository.
- The tracking page only exposes name, country and status.
- Real client information is not used in screenshots or demos.

## Possible Future Improvements

- Separate admin and officer roles
- WhatsApp message templates for status updates
- Online deployment with HTTPS

## Author

Ummay Israt Riche