import socket
import time
import random
import os
import secrets
import json
import sys
from datetime import datetime

MONITOR_HOST = "127.0.0.1"
MONITOR_PORT = 5001
SERVICE_HOST = "127.0.0.1"
SERVICE_PORT = 5002

PRIMARY_HEARTBEAT_PORT = 5003
BACKUP_CONTROL_PORT = 5004
BACKUP_HEARTBEAT_PORT = 5005

CHECKPOINT_FILE = "checkpoint.json"
HEARTBEAT_INTERVAL = 1.0
CHECKPOINT_INTERVAL = 2.0
CRASH_PROBABILITY = 0.00

# Dummy credentials for the prototype only
USERS = {
    "alice": "password123",
    "bob": "test456"
}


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

def send_heartbeat(sock, role):
    message = json.dumps({
        "type": "HEARTBEAT",
        "role": role
    }).encode("utf-8")
    sock.sendto(message, (MONITOR_HOST, MONITOR_PORT))


def authenticate(username, password):
    if USERS.get(username) == password:
        # Demonstration token only; not a production session system.
        return secrets.token_hex(16)
    return None


def handle_request(data, state):
    state["total_requests"] += 1

    try:
        request = json.loads(data.decode("utf-8"))
        if not isinstance(request, dict):
            raise ValueError("Request must be a JSON object")
        username = request.get("username", "")
        password = request.get("password", "")


        if not isinstance(username, str) or not isinstance(password, str):
            raise ValueError("Invalid credential types")

        token = authenticate(username, password)

        if token:
            state["successful_logins"] += 1
            return {
                "status": "success",
                "message": "Authentication successful",
                "token": token
            }

        state["denied_logins"] += 1
        return {
            "status": "denied",
            "message": "Invalid credentials"
        }

    except (ValueError, UnicodeDecodeError, AttributeError):
        return {
            "status": "error",
            "message": "Invalid request format"
        }


def run_active_service(role, heartbeat_port, state):
    heartbeat_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    heartbeat_sock.bind((SERVICE_HOST, heartbeat_port))

    server_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_sock.bind((SERVICE_HOST, SERVICE_PORT))
    server_sock.settimeout(0.2)

    now = time.monotonic()
    next_heartbeat = now
    next_checkpoint = now

    print(f"[{timestamp()}] {role} authentication service is ACTIVE")
    print(f"Listening on {SERVICE_HOST}:{SERVICE_PORT}")

    try:
        while True:
            now = time.monotonic()

            if now >= next_heartbeat:
                send_heartbeat(heartbeat_sock, role)
                next_heartbeat = now + HEARTBEAT_INTERVAL

            if now >= next_checkpoint:
                try:
                    save_checkpoint(state)
                except OSError as error:
                    print(f"[{timestamp()}] Checkpoint error: {error}")

                next_checkpoint = now + CHECKPOINT_INTERVAL

            try:
                data, client_address = server_sock.recvfrom(4096)
            except socket.timeout:
                continue

            # Simulated crashes apply only to the primary.
            if role == "primary" and random.random() < CRASH_PROBABILITY:
                print(
                    f"[{timestamp()}] Simulated primary failure",
                    flush=True
                )
                os._exit(1)

            response = handle_request(data, state)

            server_sock.sendto(
                json.dumps(response).encode("utf-8"),
                client_address
            )

            print(
                f"[{timestamp()}] {role}: "
                f"request processed ({response['status']})"
            )

    except KeyboardInterrupt:
        print(f"\n[{timestamp()}] {role} service stopped")
    finally:
        server_sock.close()
        heartbeat_sock.close()


def run_backup():
    # The backup waits here
    control_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    control_sock.bind((SERVICE_HOST, BACKUP_CONTROL_PORT))

    print(f"[{timestamp()}] Warm standby is READY")
    print(f"Waiting for activation on port {BACKUP_CONTROL_PORT}")

    try:
        while True:
            data, _ = control_sock.recvfrom(1024)

            if data == b"ACTIVATE":
                print(f"[{timestamp()}] Backup activation received")
                break
    finally:
        control_sock.close()

    state = load_checkpoint()

    print(f"[{timestamp()}] Restored checkpoint: {state}")

    # The primary should have exited
    run_active_service("backup", BACKUP_HEARTBEAT_PORT, state)


def run_primary():
    state = load_checkpoint()
    print(f"[{timestamp()}] Primary restored state: {state}")

    save_checkpoint(state)

    run_active_service("primary", PRIMARY_HEARTBEAT_PORT, state)


if __name__ == "__main__":
    role = sys.argv[1].lower() if len(sys.argv) > 1 else "primary"

    if role == "primary":
        run_primary()
    elif role == "backup":
        run_backup()
    else:
        print("Usage: python auth_service.py [primary|backup]")
        sys.exit(1)
