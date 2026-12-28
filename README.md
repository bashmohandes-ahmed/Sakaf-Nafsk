# Sakaf-Nafsk — ثقف نفسك

A small question-and-answer community web app built with Flask and SQLAlchemy.
Registered users ask questions, answer each other, and browse the latest
discussion from a simple server-rendered interface.

## Features

- **Accounts** — sign up and log in with session-based authentication;
  passwords are stored as werkzeug hashes, never in plaintext.
- **Questions** — post a question with a title and body; newest first on the home page.
- **Answers** — reply to any question; answers are tied to their author.
- **Relational model** — `User`, `Question` and `Answer` tables with cascading deletes.
- **SQLite storage** — zero-config database created automatically on first run.

## Tech stack

- Python · Flask · Flask-SQLAlchemy · SQLite
- Server-rendered HTML templates (`base.html`, `index.html`, `login.html`, `signup.html`, `question_detail.html`)

## Run locally

```bash
pip install -r requirements.txt
python app.py
# then visit http://localhost:5000
```

Configuration comes from the environment:

| Variable | Purpose |
| --- | --- |
| `SECRET_KEY` | Session signing key. Set a long random value in production; without it an ephemeral key is generated per process (sessions reset on restart). |
| `DATABASE_URL` | SQLAlchemy database URI (default `sqlite:///site.db`). |
| `SESSION_COOKIE_SECURE=1` | Mark the session cookie Secure (HTTPS deployments). |
| `FLASK_DEBUG=1` | Enable the Flask debugger for local development only. |

> **Upgrading:** the user table now stores `password_hash` instead of a
> plaintext `password` column, so an existing `site.db` from before this
> change must be recreated (accounts cannot be migrated from plaintext).

## Tests

```bash
pip install pytest
python -m pytest tests/ -q
```

## Author

**Ahmed Farag** — Computer & Telecommunication Engineering student, Mansoura National University.
[GitHub](https://github.com/bashmohandes-ahmed) · [Portfolio](https://bashmohandes-ahmedgithubio.vercel.app) · [LinkedIn](https://www.linkedin.com/in/ahmed-f-208266329/)

## License

MIT — see [LICENSE](LICENSE).
