"""Route tests for Sakaf-Nafsk. Run: python -m pytest tests/ -q"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
os.environ['DATABASE_URL'] = 'sqlite:///' + os.path.join(
    tempfile.mkdtemp(), 'test.db')
os.environ.setdefault('SECRET_KEY', 'test-only-not-a-real-secret')

import app as sakaf  # noqa: E402


def fresh_client():
    with sakaf.app.app_context():
        sakaf.db.drop_all()
        sakaf.db.create_all()
    return sakaf.app.test_client()


def signup(client, username='ahmed', email='a@b.com', password='longenough1'):
    return client.post('/signup', data={
        'username': username, 'email': email, 'password': password})


def login(client, email='a@b.com', password='longenough1'):
    return client.post('/login', data={'email': email, 'password': password})


def test_signup_hashes_password():
    client = fresh_client()
    assert signup(client).status_code == 302
    with sakaf.app.app_context():
        user = sakaf.User.query.one()
        assert 'longenough1' not in user.password_hash
        assert user.password_hash.startswith(('scrypt:', 'pbkdf2:'))


def test_signup_rejects_short_password_and_bad_email():
    client = fresh_client()
    assert b'at least 8' in signup(client, password='short').data
    assert b'valid email' in signup(client, email='nope').data


def test_email_is_case_insensitive_for_duplicates_and_login():
    client = fresh_client()
    signup(client, email='A@B.com')
    assert b'already registered' in signup(
        client, username='other', email='a@b.com').data
    assert login(client, email='a@b.com').status_code == 302


def test_login_rejects_wrong_password():
    client = fresh_client()
    signup(client)
    assert b'Invalid email or password' in login(
        client, password='wrong-password').data


def test_ask_answer_flow_and_empty_answer_rejected():
    client = fresh_client()
    signup(client)
    login(client)
    assert client.get('/ask').status_code == 200
    client.post('/ask', data={'question_title': 'Why?',
                              'question_content': 'Details'})
    assert b'Why?' in client.get('/').data
    client.post('/question/1/answer', data={'answer_content': '   '})
    with sakaf.app.app_context():
        assert sakaf.Answer.query.count() == 0
    client.post('/question/1/answer', data={'answer_content': 'Because.'})
    assert b'Because.' in client.get('/question/1').data


def test_logout_requires_post():
    client = fresh_client()
    signup(client)
    login(client)
    assert client.get('/logout').status_code == 405
    assert client.post('/logout').status_code == 302
    assert client.get('/').status_code == 302  # back to login
