# Sakaf-Nafsk — ثقف نفسك

A small question-and-answer community web app built with Flask and SQLAlchemy.
Registered users ask questions, answer each other, and browse the latest
discussion from a simple server-rendered interface.

## Features

- **Accounts** — sign up and log in with session-based authentication.
- **Questions** — post a question with a title and body; newest first on the home page.
- **Answers** — reply to any question; answers are tied to their author.
- **Relational model** — `User`, `Question` and `Answer` tables with cascading deletes.
- **SQLite storage** — zero-config database created automatically on first run.

## Tech stack

- Python · Flask · Flask-SQLAlchemy · SQLite
- Server-rendered HTML templates (`base.html`, `index.html`, `login.html`, `signup.html`, `question_detail.html`)

## Run locally

```bash
pip install flask flask-sqlalchemy
python app.py
# then visit http://localhost:5000
```

## Author

**Ahmed Farag** — Computer & Telecommunication Engineering student, Mansoura National University.
[GitHub](https://github.com/bashmohandes-ahmed) · [Portfolio](https://bashmohandes-ahmedgithubio.vercel.app) · [LinkedIn](https://www.linkedin.com/in/ahmed-f-208266329/)

## License

MIT — see [LICENSE](LICENSE).
