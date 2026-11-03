import socket
import time
import random
import os
import secrets
import json
from datetime import datetime
from checkpoint import load_checkpoint, save_checkpoint

MONITOR_HOST = "127.0.0.1"
MONITOR_PORT = 5001
SERVICE_HOST = "127.0.0.1"
SERVICE_PORT = 5002

PRIMARY_HEARTBEAT_PORT = 5003

HEARTBEAT_INTERVAL = 1.0
CHECKPOINT_INTERVAL = 2.0
CRASH_PROBABILITY = 0.05

# Dummy credentials for the prototype only
USERS = {
    "alice": "password123",
    "bob": "test456"
}


def timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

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

        if request.get("action") == "memory":
            return {
                "status": "ok",
                "state": state
            }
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
            response["node"] = role

            try:
                save_checkpoint(state)
            except OSError as error:
                print(f"[{timestamp()}] Checkpoint error: {error}")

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


def run_primary():
    state = load_checkpoint()
    print(f"[{timestamp()}] Primary restored state: {state}")

    save_checkpoint(state)

    run_active_service("primary", PRIMARY_HEARTBEAT_PORT, state)


if __name__ == "__main__":
    run_primary()