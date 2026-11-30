# Deliberately unsafe example for review_rules.py (never deploy this).
import hashlib
import pickle
import random
import subprocess

import requests
import yaml


def find_user(cur, email):
    cur.execute(f"SELECT id FROM users WHERE email = '{email}'")
    return cur.fetchone()


def convert(name):
    subprocess.run(f"ffmpeg -i {name} out.mp4", shell=True)


def load_settings(text):
    return yaml.load(text)


def restore(blob):
    return pickle.loads(blob)


def store_password(pw):
    return hashlib.md5(pw.encode()).hexdigest()


def reset_token():
    token = str(random.randint(100000, 999999))
    return token


def fetch(url):
    return requests.get(url, verify=False)
