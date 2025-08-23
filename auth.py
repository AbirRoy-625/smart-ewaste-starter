# import json, os, hashlib

# USERS_FILE = "users.json"

# def load_users():
#     if os.path.exists(USERS_FILE):
#         with open(USERS_FILE, "r") as f:
#             return json.load(f)
#     return {}

# def save_users(users):
#     with open(USERS_FILE, "w") as f:
#         json.dump(users, f, indent=4)

# def hash_password(password: str) -> str:
#     return hashlib.sha256(password.encode()).hexdigest()

# def signup(username: str, password: str, role: str) -> bool:
#     users = load_users()
#     if username in users:
#         return False
#     users[username] = {"password": hash_password(password), "role": role}
#     save_users(users)
#     return True

# def login(username: str, password: str):
#     users = load_users()
#     if username in users and users[username]["password"] == hash_password(password):
#         return users[username]["role"]
#     return None
# auth.py
import json
import os

USER_FILE = "users.json"

# ---------- Load Users ----------
def load_users():
    if os.path.exists(USER_FILE):
        with open(USER_FILE, "r") as f:
            return json.load(f)
    return {}

# ---------- Save Users ----------
def save_users(users):
    with open(USER_FILE, "w") as f:
        json.dump(users, f, indent=4)

# ---------- Signup ----------
def signup(username, password, role):
    users = load_users()
    if username in users:
        return False  # user exists
    users[username] = {"password": password, "role": role}
    save_users(users)
    return True

# ---------- Login ----------
def login(username, password):
    users = load_users()
    if username in users and users[username]["password"] == password:
        return users[username]["role"]
    return None
