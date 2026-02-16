# MentorHub

A generic matching system for finding mentors based on job titles, tools, and interests.

## Project Structure

-   **`backend/`**: FastAPI application handling the matching logic.
    -   `main.py`: API entry point.
    -   `mentor_matching_system.py`: Core matching logic (TF-IDF).
    -   `mentors.json`: Dataset of 500+ mentors.
-   **`frontend/`**: Responsive web interface.
    -   `index.html`: Landing page and application form.
    -   `app.js`: Frontend logic.
    -   `style.css`: Modern dark-theme styling.

## Quick Start
### 1. Start Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```
API runs at `http://localhost:8000`.

### 2. Start Frontend
Open `frontend/index.html` in your browser.
OR serve it:
```bash
cd frontend
python3 -m http.server 3000
```
Visit `http://localhost:3000`.
