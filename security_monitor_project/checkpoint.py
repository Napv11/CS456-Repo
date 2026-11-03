import os
import json
from datetime import datetime

CHECKPOINT_FILE = "checkpoint.json"

def timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def default_state():
    return {
        "total_requests": 0,
        "successful_logins": 0,
        "denied_logins": 0
    }

def load_checkpoint():
    try:
        with open(CHECKPOINT_FILE, "r", encoding="utf-8") as file:
            state = json.load(file)

        defaults = default_state()
        for key in defaults:
            if type(state.get(key)) is not int or state[key] < 0:
                raise ValueError("Invalid checkpoint state")

        return state

    except FileNotFoundError:
        return default_state()
    except (ValueError, OSError, TypeError):
        print(f"[{timestamp()}] Invalid checkpoint; using default state")
        return default_state()

def save_checkpoint(state):
    temp_file = CHECKPOINT_FILE + ".tmp"

    with open(temp_file, "w", encoding="utf-8") as file:
        json.dump(state, file)
        file.flush()
        os.fsync(file.fileno())

    # Replace atomically so recovery does not read a partial file.
    os.replace(temp_file, CHECKPOINT_FILE)