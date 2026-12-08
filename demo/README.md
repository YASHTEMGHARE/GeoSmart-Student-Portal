# GeoSmart Student Portal (JSON version)

A Flask-based student portal with student registration/login, a protected dashboard, GPS attendance, attendance history, and a Leaflet/OpenStreetMap campus map.

## 1. Requirements

- Python 3.10 or newer
- Windows, macOS, or Linux
- Internet connection for Leaflet and OpenStreetMap map tiles

No MySQL installation is needed. Student accounts and attendance are stored in the root `users.json` file.

## 2. Run on Windows (PowerShell)

1. Extract `GeoSmart_Student_Portal_JSON.zip`.
2. Open the extracted `demo` folder in VS Code.
3. Open Terminal > New Terminal.
4. Create a virtual environment:

   ```powershell
   py -m venv venv
   ```

5. Activate it:

   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, run this once in the current terminal and activate again:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\venv\Scripts\Activate.ps1
   ```

6. Install dependencies:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

7. Open `.env` and update:
   - `SECRET_KEY`: set a long random secret string.
   - `CAMPUS_NAME`: your college name.
   - `CAMPUS_LATITUDE` and `CAMPUS_LONGITUDE`: the exact latitude/longitude of your college.
   - `CAMPUS_RADIUS_METRES`: the allowed distance from the campus centre (for example, 200 or 300).

   The included coordinates are only a Pune city-centre example. They are NOT your college's verified coordinates. If you leave them unchanged, GPS attendance will only accept locations around those example coordinates.

8. Start the application:

   ```powershell
   python backend/app.py
   ```

9. Open this URL in your browser:

   `http://127.0.0.1:5000`

## 3. Features and routes

| Feature | URL |
|---|---|
| Home | `/` |
| Register | `/register` |
| Login | `/login` |
| Dashboard (login required) | `/dashboard` |
| GPS attendance + history (login required) | `/attendance` |
| Campus map (login required) | `/campus-map` |
| Register API | `POST /api/register` |
| Login API | `POST /api/login` (Student ID or registered email) |
| Mark attendance API | `POST /api/attendance` |
| Attendance history API | `GET /api/attendance` |
| Logout | `/logout` |

## 4. How JSON storage works

`users.json` is created with this structure:

```json
{
  "users": [],
  "attendance": []
}
```

Passwords are stored as Werkzeug password hashes, not as plain text. Attendance records include student ID, date/time, coordinates, distance from the configured campus centre, and status.

Back up `users.json` regularly. Do not manually edit it while the application is running. This JSON implementation is suitable for a student project/demo with light use; it is not a substitute for a transactional database in a large production system.

## 5. GPS notes

- Browser geolocation normally works on `localhost` and HTTPS sites.
- Allow location permission when the browser asks.
- The backend checks the distance between the browser coordinates and the configured campus centre.
- A student can mark attendance once per calendar day.
- GPS coordinates alone are not strong proof of physical presence; browser/device location can be spoofed. For real institutional attendance, combine this with supervised QR/OTP or another verification method.

## 6. Project structure

```text
demo/
├── backend/
│   ├── app.py
│   ├── routes.py
│   └── storage.py
├── frontend/
│   ├── templates/
│   │   ├── index.html
│   │   ├── register.html
│   │   ├── login.html
│   │   ├── dashboard.html
│   │   ├── attendance.html
│   │   └── campus_map.html
│   └── static/
│       ├── css/style.css
│       └── js/
│           ├── main.js
│           ├── attendance.js
│           └── map.js
├── users.json
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## 7. Troubleshooting

**`ModuleNotFoundError: No module named 'flask'`**
Activate `venv` and run `pip install -r requirements.txt`.

**PowerShell says scripts are disabled**
Use the `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` command shown above.

**GPS says permission denied**
Allow location access in the browser. Use `http://127.0.0.1:5000` rather than opening the HTML file directly.

**Attendance says you are outside campus**
Check the exact campus latitude/longitude and allowed radius in `.env`. The supplied coordinates are only example values.

**Map is blank**
Check your internet connection; Leaflet and OpenStreetMap tiles are loaded from external services.

**Login/registration reports JSON storage error**
Ensure `users.json` is valid JSON and the project folder is writable. The app can initialize an empty file if it is missing or empty, but it will not overwrite a non-empty malformed file.
