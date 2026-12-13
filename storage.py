# Saves unlocked levels and stars in a small file

import json
import os

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                    "progress.json")


def load():
    try:
        with open(FILE) as file:
            data = json.load(file)
        return {"unlocked": data["unlocked"], "stars": data["stars"]}
    except (OSError, ValueError, KeyError):
        return {"unlocked": 1, "stars": {}}


def save(progress):
    try:
        with open(FILE, "w") as file:
            json.dump(progress, file)
    except OSError:
        pass
