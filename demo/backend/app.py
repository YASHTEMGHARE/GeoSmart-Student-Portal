import os
import sys
from pathlib import Path
from flask import Flask

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

try:
    from dotenv import load_dotenv
    load_dotenv(BASE_DIR / ".env")
except ImportError:
    pass

from routes import routes

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "frontend" / "templates"),
    static_folder=str(BASE_DIR / "frontend" / "static"),
    static_url_path="/static"
)
app.secret_key = os.getenv("SECRET_KEY", "development-only-change-this-secret-key")
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE", "false").lower() == "true",
    CAMPUS_NAME=os.getenv("CAMPUS_NAME", "GeoSmart Campus"),
    # Replace these example Pune coordinates with the exact coordinates of your college.
    CAMPUS_LATITUDE=float(os.getenv("CAMPUS_LATITUDE", "18.5204")),
    CAMPUS_LONGITUDE=float(os.getenv("CAMPUS_LONGITUDE", "73.8567")),
    CAMPUS_RADIUS_METRES=float(os.getenv("CAMPUS_RADIUS_METRES", "300"))
)
app.register_blueprint(routes)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=os.getenv("FLASK_DEBUG", "true").lower() == "true")
