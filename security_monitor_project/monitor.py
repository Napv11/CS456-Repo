import socket
import time
import json
from datetime import datetime

MONITOR_HOST = "127.0.0.1"
MONITOR_PORT = 5001

BACKUP_CONTROL_PORT = 5004
PRIMARY_HEARTBEAT_PORT = 5003
BACKUP_HEARTBEAT_PORT = 5005

HEARTBEAT_TIMEOUT = 3.0
LOG_FILE = "incidents.log"


def timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def log_incident(message):
    with open(LOG_FILE, "a", encoding="utf-8") as log:
        log.write(f"[{timestamp()}] {message}\n")


def main():
    monitor_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    monitor_sock.bind((MONITOR_HOST, MONITOR_PORT))
    monitor_sock.settimeout(0.2)

    control_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    active_role = "primary"
    last_heartbeat = None
    role_started_at = time.monotonic()
    alert_reported = False
    restored_logged = False

    print(f"[{timestamp()}] Heartbeat monitor started")
    print(f"Listening on {MONITOR_HOST}:{MONITOR_PORT}")
    print(f"Failure timeout: {HEARTBEAT_TIMEOUT} seconds")

    try:
        while True:
            try:
                data, address = monitor_sock.recvfrom(1024)

                try:
                    message = json.loads(data.decode("utf-8"))
                except (ValueError, UnicodeDecodeError):
                    message = {}

                expected_port = (
                    PRIMARY_HEARTBEAT_PORT
                    if active_role == "primary"
                    else BACKUP_HEARTBEAT_PORT
                )

                if (
                    message.get("type") == "HEARTBEAT"
                    and message.get("role") == active_role
                    and address[0] == MONITOR_HOST
                    and address[1] == expected_port
                ):
                    last_heartbeat = time.monotonic()
                    if active_role == "backup" and not restored_logged:
                        message = "[Service Restored] Backup heartbeat received"
                        print(f"[{timestamp()}] {message}", flush=True)
                        log_incident(message)
                        restored_logged = True
                    print(
                        f"[{timestamp()}] Heartbeat received "
                        f"from {active_role}"
                    )

            except socket.timeout:
                pass

            now = time.monotonic()
            reference_time = (
                last_heartbeat
                if last_heartbeat is not None
                else role_started_at
            )

            if now - reference_time > HEARTBEAT_TIMEOUT:
                if active_role == "primary":
                    message = "[Crash Detected] Primary heartbeat timeout"
                    print(f"[{timestamp()}] {message}", flush=True)
                    log_incident(message)

                    # Switches expected heartbeats before activation.
                    active_role = "backup"
                    last_heartbeat = None
                    role_started_at = time.monotonic()

                    control_sock.sendto(
                        b"ACTIVATE",
                        (MONITOR_HOST, BACKUP_CONTROL_PORT)
                    )
                    message = "[Failover Triggered] ACTIVATE send to backup"
                    print(f"[{timestamp()}] {message}", flush=True)
                    log_incident(message)

                elif not alert_reported:
                    message = (
                        "CRITICAL: Backup heartbeat timeout. "
                        "Failover may have failed."
                    )
                    print(f"[{timestamp()}] {message}", flush=True)
                    log_incident(message)
                    alert_reported = True

    except KeyboardInterrupt:
        print(f"\n[{timestamp()}] Monitor stopped")
    finally:
        monitor_sock.close()
        control_sock.close()


if __name__ == "__main__":
    main()