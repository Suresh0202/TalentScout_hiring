
import json
import os

def save_candidate_data(info, filename="candidates.json"):
    data = []
    if os.path.exists(filename):
        with open(filename, "r") as f:
            try:
                data = json.load(f)
            except:
                pass
    data.append(info)
    with open(filename, "w") as f:
        json.dump(data, f, indent=2)

