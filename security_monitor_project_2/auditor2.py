
import json
import os
from datetime import datetime

CHECKPOINT_FILE = "checkpoint.json"
BACKUP_FILE = "checkpoint.json.audit-backup"


def timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def log(message):

    print(
        f"[{timestamp()}] {message}",
        flush=True
    )


def tamper_checkpoint():

    if not os.path.exists(CHECKPOINT_FILE):
        log("FAIL: Checkpoint does not exist")
        return

    if os.path.exists(BACKUP_FILE):
        log("FAIL: An audit backup already exists.")
        log("Restore the previous test before starting another.")
        return

    # Preserve original checkpoint bytes.
    with open(CHECKPOINT_FILE, "rb") as file:
        original = file.read()

    try:

        checkpoint = json.loads(original.decode("utf-8"))

        state = checkpoint["state"]

        if type(state["successful_logins"]) is not int:
            raise ValueError("Invalid counter")

        # Modify a valid value without updating the signature.
        state["successful_logins"] += 100

        with open(BACKUP_FILE, "wb") as file:
            file.write(original)

        with open(CHECKPOINT_FILE, "w", encoding="utf-8") as file:
            json.dump(checkpoint, file)

        log("PASS: Checkpoint tampering simulated")
        log("A valid counter was modified.")
        log("The original HMAC signature was left unchanged.")
        log("The backup should reject this checkpoint.")

    except (ValueError, KeyError, TypeError, OSError) as error:

        log(f"FAIL: Could not tamper with checkpoint: {error}")


def restore_checkpoint():

    if not os.path.exists(BACKUP_FILE):
        log("FAIL: No audit backup found")
        return

    with open(BACKUP_FILE, "rb") as file:
        original = file.read()

    with open(CHECKPOINT_FILE, "wb") as file:
        file.write(original)

    os.remove(BACKUP_FILE)

    log("PASS: Original checkpoint restored")


def main():

    print("\nRED-TEAM AUDITOR: SCENARIO 2")
    print("============================")
    print("1. Tamper with checkpoint")
    print("2. Restore original checkpoint")

    choice = input("\nChoose an option: ").strip()

    if choice == "1":
        tamper_checkpoint()

    elif choice == "2":
        restore_checkpoint()

    else:
        log("Invalid selection")


if __name__ == "__main__":
    main()
