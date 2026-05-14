import json
import os

PROFILE_PATH = "cleaning_profiles/profile.json"

def save_rules(rules):
    os.makedirs(os.path.dirname(PROFILE_PATH), exist_ok=True)
    with open(PROFILE_PATH, "w") as f:
        json.dump(rules, f, indent=4)

def load_rules():
    if os.path.exists(PROFILE_PATH):
        with open(PROFILE_PATH, "r") as f:
            return json.load(f)
    return {}
