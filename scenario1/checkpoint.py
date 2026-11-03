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
    if not os.path.exists(CHECKPOINT_FILE):
        print(f"[{timestamp()}] No checkpoint found.")
        return default_state()

    try:
        with open(CHECKPOINT_FILE, "r", encoding="utf-8") as file:
            state = json.load(file)

        defaults = default_state()

        if not isinstance(state, dict):
            raise ValueError("Checkpoint must contain a dictionary")

        if set(state.keys()) != set(defaults.keys()):
            raise ValueError("Checkpoint fields do not match")

        for key in defaults:
            if type(state[key]) is not int or state[key] < 0:
                raise ValueError(f"Invalid value for {key}")

        print(f"[{timestamp()}] Checkpoint validated.")
        return state

    except (ValueError, OSError, TypeError) as error:
        raise RuntimeError(
            f"Checkpoint recovery failed: {error}"
        ) from error


def save_checkpoint(state):
    defaults = default_state()

    if not isinstance(state, dict) or set(state) != set(defaults):
        raise ValueError("Invalid state structure")

    for key in defaults:
        if type(state[key]) is not int or state[key] < 0:
            raise ValueError(f"Invalid state value: {key}")

    temp_file = CHECKPOINT_FILE + ".tmp"

    with open(temp_file, "w", encoding="utf-8") as file:
        json.dump(state, file)
        file.flush()
        os.fsync(file.fileno())

    os.replace(temp_file, CHECKPOINT_FILE)

    print(f"[{timestamp()}] Checkpoint saved.")