import socket
import time
import random
import os
import secrets
import json

from datetime import datetime
from checkpoint import load_checkpoint, save_checkpoint

DROP_PRIMARY_HEARTBEATS = False

# Network configuration
MONITOR_HOST = "127.0.0.1"
MONITOR_PORT = 5001

SERVICE_HOST = "127.0.0.1"
SERVICE_PORT = 5002

PRIMARY_HEARTBEAT_PORT = 5003

# Timing configuration
HEARTBEAT_INTERVAL = 1.0
CHECKPOINT_INTERVAL = 2.0

# Crash simulation
CRASH_PROBABILITY = 0.3


# Dummy credentials for prototype only
USERS = {
    "alice": "password123",
    "bob": "test456"
}


def timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def log_event(message):
    print(f"[{timestamp()}] {message}", flush=True)


def send_heartbeat(sock, role):

    # Simulate heartbeat packet loss without crashing primary.
    if role == "primary" and DROP_PRIMARY_HEARTBEATS:
        return

    message = json.dumps({
        "type": "HEARTBEAT",
        "role": role
    }).encode("utf-8")

    sock.sendto(
        message,
        (MONITOR_HOST, MONITOR_PORT)
    )


def authenticate(username, password):
    if USERS.get(username) == password:
        return secrets.token_hex(16)

    return None


def handle_request(data, state):

    state["total_requests"] += 1

    try:
        request = json.loads(data.decode("utf-8"))

        if not isinstance(request, dict):
            raise ValueError("Request must be a JSON object")

        # Testing endpoint for checking recovered state.
        if request.get("action") == "memory":
            return {
                "status": "ok",
                "state": state.copy()
            }

        username = request.get("username", "")
        password = request.get("password", "")

        if not isinstance(username, str):
            raise ValueError("Invalid username")

        if not isinstance(password, str):
            raise ValueError("Invalid password")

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

    heartbeat_sock = socket.socket(
        socket.AF_INET,
        socket.SOCK_DGRAM
    )

    server_sock = socket.socket(
        socket.AF_INET,
        socket.SOCK_DGRAM
    )

    try:
        # Bind heartbeat socket
        heartbeat_sock.bind(
            (SERVICE_HOST, heartbeat_port)
        )

        # Bind client-facing service socket
        server_sock.bind(
            (SERVICE_HOST, SERVICE_PORT)
        )

        server_sock.settimeout(0.2)

        now = time.monotonic()

        next_heartbeat = now
        next_checkpoint = now

        log_event(f"{role.upper()} AUTHENTICATION SERVICE ACTIVE")

        log_event(
            f"Listening on {SERVICE_HOST}:{SERVICE_PORT}"
        )

        if role == "backup":
            log_event(
                "SERVICE RESTORED: Backup is listening "
                "and ready for client requests"
            )

        while True:

            now = time.monotonic()

            # Send heartbeat
            if now >= next_heartbeat:

                try:
                    send_heartbeat(
                        heartbeat_sock,
                        role
                    )

                except OSError as error:
                    log_event(
                        f"Heartbeat error: {error}"
                    )

                next_heartbeat = (
                    now + HEARTBEAT_INTERVAL
                )

            # Periodic checkpoint
            if now >= next_checkpoint:

                try:
                    save_checkpoint(state)

                except (OSError, ValueError, TypeError) as error:
                    log_event(
                        f"Checkpoint error: {error}"
                    )

                next_checkpoint = (
                    now + CHECKPOINT_INTERVAL
                )

            # Receive client request
            try:
                data, client_address = server_sock.recvfrom(4096)

            except socket.timeout:
                continue

            except OSError as error:
                log_event(
                    f"Socket error: {error}"
                )
                break

            # Simulated primary failure
            if role == "primary":

                if random.random() < CRASH_PROBABILITY:

                    log_event(
                        "SIMULATED PRIMARY FAILURE"
                    )

                    # Simulates abrupt process termination.
                    os._exit(1)

            # Process authentication request
            response = handle_request(
                data,
                state
            )

            response["node"] = role

            # Save updated state after each request
            try:
                save_checkpoint(state)

            except (OSError, ValueError, TypeError) as error:
                log_event(
                    f"CRITICAL: Checkpoint save failed: {error}"
                )

            # Send response
            try:
                server_sock.sendto(
                    json.dumps(response).encode("utf-8"),
                    client_address
                )

            except OSError as error:
                log_event(
                    f"Response transmission error: {error}"
                )

            log_event(
                f"{role}: request processed "
                f"({response['status']})"
            )

    except KeyboardInterrupt:

        log_event(
            f"{role.upper()} SERVICE STOPPED"
        )

    except OSError as error:

        log_event(
            f"{role.upper()} SERVICE STARTUP FAILED: {error}"
        )

        raise

    finally:

        server_sock.close()
        heartbeat_sock.close()


def run_primary():

    try:
        state = load_checkpoint()

    except RuntimeError as error:

        log_event(
            f"CRITICAL: Cannot restore primary state: {error}"
        )

        return

    log_event(
        f"Primary restored state: {state}"
    )

    try:
        save_checkpoint(state)

    except (OSError, ValueError, TypeError) as error:

        log_event(
            f"CRITICAL: Initial checkpoint failed: {error}"
        )

        return

    run_active_service(
        "primary",
        PRIMARY_HEARTBEAT_PORT,
        state
    )


if __name__ == "__main__":
    run_primary()