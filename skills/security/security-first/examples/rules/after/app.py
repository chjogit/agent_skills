# The same functions written safely.
import secrets
import subprocess

import requests
import yaml
from django.contrib.auth.hashers import make_password


def find_user(cur, email):
    cur.execute("SELECT id FROM users WHERE email = %s", [email])
    return cur.fetchone()


def convert(name):
    subprocess.run(["ffmpeg", "-i", name, "out.mp4"], check=True)


def load_settings(text):
    return yaml.safe_load(text)


def store_password(pw):
    return make_password(pw)


def reset_token():
    return f"{secrets.randbelow(10**6):06d}"


def fetch(url):
    return requests.get(url, timeout=10)
