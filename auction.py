# import json, os

# DATA_FILE = "auction_data.json"

# def load_data():
#     if os.path.exists(DATA_FILE):
#         with open(DATA_FILE, "r") as f:
#             try:
#                 data = json.load(f)
#                 if isinstance(data, dict):
#                     return data
#                 else:
#                     return {}
#             except json.JSONDecodeError:
#                 return {}
#     return {}

# def save_data(data):
#     with open(DATA_FILE, "w") as f:
#         json.dump(data, f, indent=4)

# def init_data(session_state):
#     if "auction_items" not in session_state:
#         session_state["auction_items"] = load_data()
#     if not isinstance(session_state["auction_items"], dict):
#         session_state["auction_items"] = {}

# def get_user_items(session_state, username):
#     data = session_state["auction_items"]
#     if isinstance(data, dict):
#         return data.get(username, [])
#     return []

# def add_user_item(session_state, username, item):
#     data = session_state["auction_items"]
#     if username not in data:
#         data[username] = []
#     data[username].append(item)
#     save_data(data)

# def update_data(session_state):
#     save_data(session_state["auction_items"])
# auction.py
import json
import os

DATA_FILE = "auction_data.json"

# ---------- Data Init ----------
def init_data(session_state):
    if "auction_items" not in session_state:
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r") as f:
                try:
                    data = json.load(f)
                    # Validate & repair data
                    cleaned_data = {}
                    for owner, items in data.items():
                        valid_items = []
                        for item in items:
                            if isinstance(item, dict):
                                # ensure all required keys exist
                                valid_items.append({
                                    "name": item.get("name", "Unnamed Item"),
                                    "desc": item.get("desc", ""),
                                    "base_price": item.get("base_price", 0),
                                    "bids": item.get("bids", [])
                                })
                        cleaned_data[owner] = valid_items
                    session_state["auction_items"] = cleaned_data
                except json.JSONDecodeError:
                    # if file corrupted, reset
                    session_state["auction_items"] = {}
        else:
            session_state["auction_items"] = {}

# ---------- Get Items ----------
def get_user_items(session_state, username):
    return session_state["auction_items"].get(username, [])

# ---------- Add New Item ----------
def add_user_item(session_state, username, item):
    if username not in session_state["auction_items"]:
        session_state["auction_items"][username] = []
    # force valid structure
    safe_item = {
        "name": item.get("name", "Unnamed Item"),
        "desc": item.get("desc", ""),
        "base_price": item.get("base_price", 0),
        "bids": item.get("bids", [])
    }
    session_state["auction_items"][username].append(safe_item)
    update_data(session_state)

# ---------- Update Data ----------
def update_data(session_state):
    with open(DATA_FILE, "w") as f:
        json.dump(session_state["auction_items"], f, indent=4)

