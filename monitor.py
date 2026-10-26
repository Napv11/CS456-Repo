import socket
import time
from datetime import datetime

MONITOR_HOST = "127.0.0.1"
MONITOR_PORT = 5001
monitor_started = time.monotonic()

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

    last_heartbeat = None
    monitor_started = time.monotonic()
    alert_reported = False

    print(f"[{timestamp()}] Heartbeat monitor started")
    print(f"Listening on {MONITOR_HOST}:{MONITOR_PORT}")
    print(f"Failure timeout: {HEARTBEAT_TIMEOUT} seconds")

    try:
        while True:
            try:
                data, address = monitor_sock.recvfrom(1024)

                if data == b"HEARTBEAT":
                    last_heartbeat = time.monotonic()

                    if not alert_reported:
                        print(
                            f"[{timestamp()}] HEARTBEAT received "
                            f"from {address}"
                        )

            except socket.timeout:
                pass

            # Check liveness even when no heartbeat arrives.
            now = time.monotonic()

            reference_time = (
                last_heartbeat
                if last_heartbeat is not None
                else monitor_started
            )

            if (
                    now - reference_time > HEARTBEAT_TIMEOUT
                    and not alert_reported
            ):
                message = (
                    "ALERT: Authentication service heartbeat timeout. "
                    "Service may have crashed or failed to start."
                )

                print(f"[{timestamp()}] {message}", flush=True)
                log_incident(message)
                alert_reported = True

    except KeyboardInterrupt:
        print(f"\n[{timestamp()}] Monitor stopped")
    finally:
        monitor_sock.close()


if __name__ == "__main__":
    main()