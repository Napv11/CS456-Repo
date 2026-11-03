
import os
import json
import hmac
import hashlib
import secrets

CHECKPOINT_FILE = "checkpoint.json"
KEY_FILE = "checkpoint.key"


def default_state():
    return {
        "total_requests": 0,
        "successful_logins": 0,
        "denied_logins": 0
    }


def get_secret_key():

    if not os.path.exists(KEY_FILE):

        key = secrets.token_bytes(32)

        with open(KEY_FILE, "wb") as file:
            file.write(key)

        return key

    with open(KEY_FILE, "rb") as file:
        key = file.read()

    if len(key) != 32:
        raise RuntimeError("Invalid checkpoint key")

    return key


def validate_state(state):

    if not isinstance(state, dict):
        raise ValueError("Invalid checkpoint format")

    expected = default_state()

    if set(state.keys()) != set(expected.keys()):
        raise ValueError("Unexpected checkpoint fields")

    for key in expected:

        if type(state[key]) is not int or state[key] < 0:
            raise ValueError(
                f"Invalid value for {key}"
            )


def calculate_signature(state, key):

    payload = json.dumps(
        state,
        sort_keys=True,
        separators=(",", ":")
    ).encode("utf-8")

    return hmac.new(
        key,
        payload,
        hashlib.sha256
    ).hexdigest()


def save_checkpoint(state):

    validate_state(state)

    key = get_secret_key()

    signature = calculate_signature(state, key)

    checkpoint = {
        "state": state,
        "signature": signature
    }

    temp_file = CHECKPOINT_FILE + ".tmp"

    with open(temp_file, "w", encoding="utf-8") as file:

        json.dump(checkpoint, file)

        file.flush()
        os.fsync(file.fileno())

    os.replace(temp_file, CHECKPOINT_FILE)

    print("[CHECKPOINT] Checkpoint saved.", flush=True)


def load_checkpoint():

    if not os.path.exists(CHECKPOINT_FILE):
        print("[CHECKPOINT] No checkpoint found. Using default state.")
        return default_state()

    try:

        with open(CHECKPOINT_FILE, "r", encoding="utf-8") as file:
            checkpoint = json.load(file)

        state = checkpoint["state"]
        signature = checkpoint["signature"]

        validate_state(state)

        key = get_secret_key()

        expected_signature = calculate_signature(
            state,
            key
        )

        if not hmac.compare_digest(
            signature,
            expected_signature
        ):

            raise RuntimeError(
                "Checkpoint integrity verification failed"
            )

        print(
            "[CHECKPOINT] Integrity verified successfully.",
            flush=True
        )

        return state

    except RuntimeError:
        raise

    except (ValueError, KeyError, TypeError, OSError) as error:

        raise RuntimeError(
            f"Checkpoint recovery failed: {error}"
        ) from error
