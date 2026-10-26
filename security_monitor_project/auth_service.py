import socket
import time
import random
import os
import secrets
import json
from datetime import datetime

MONITOR_HOST = "127.0.0.1"
MONITOR_PORT = 5001
SERVICE_PORT = 5002

HEARTBEAT_INTERVAL = 1.0
CRASH_PROBABILITY = 0.02

# Dummy credentials for the prototype only
USERS = {
    "alice": "password123",
    "bob": "test456"
}


def timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def send_heartbeat(sock):
    message = b"HEARTBEAT"
    sock.sendto(message, (MONITOR_HOST, MONITOR_PORT))


def authenticate(username, password):
    if USERS.get(username) == password:
        # Demonstration token only; not a production session system.
        return secrets.token_hex(16)
    return None


def handle_request(data):
    try:
        request = json.loads(data.decode("utf-8"))
        username = request.get("username", "")
        password = request.get("password", "")

        token = authenticate(username, password)

        if token:
            return {
                "status": "success",
                "message": "Authentication successful",
                "token": token
            }

        return {
            "status": "denied",
            "message": "Invalid credentials"
        }

    except (ValueError, UnicodeDecodeError, AttributeError):
        return {
            "status": "error",
            "message": "Invalid request format"
        }


def main():
    heartbeat_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    server_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_sock.bind(("127.0.0.1", SERVICE_PORT))
    server_sock.settimeout(0.2)

    next_heartbeat = time.monotonic()

    print(f"[{timestamp()}] Authentication service started")
    print(f"Listening on 127.0.0.1:{SERVICE_PORT}")

    try:
        while True:
            now = time.monotonic()

            if now >= next_heartbeat:
                send_heartbeat(heartbeat_sock)
                next_heartbeat = now + HEARTBEAT_INTERVAL

            try:
                data, client_address = server_sock.recvfrom(4096)
            except socket.timeout:
                continue

            # Stochastic failure injection during normal operation.
            if random.random() < CRASH_PROBABILITY:
                print(
                    f"[{timestamp()}] Simulated critical failure",
                    flush=True
                )
                os._exit(1)

            response = handle_request(data)
            server_sock.sendto(
                json.dumps(response).encode("utf-8"),
                client_address
            )

            print(
                f"[{timestamp()}] Authentication request processed: "
                f"{response['status']}"
            )

    except KeyboardInterrupt:
        print(f"\n[{timestamp()}] Authentication service stopped")
    finally:
        server_sock.close()
        heartbeat_sock.close()


if __name__ == "__main__":
    main()