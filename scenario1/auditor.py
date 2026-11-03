
import socket
import json
import time
from datetime import datetime

SERVICE_HOST = "127.0.0.1"
SERVICE_PORT = 5002

AUDIT_FILE = "audit_report.txt"


def timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def log(message):

    output = f"[{timestamp()}] {message}"

    print(output, flush=True)

    with open(AUDIT_FILE, "a", encoding="utf-8") as file:
        file.write(output + "\n")


def check_primary():

    sock = socket.socket(
        socket.AF_INET,
        socket.SOCK_DGRAM
    )

    sock.settimeout(2)

    try:

        request = {
            "action": "memory"
        }

        sock.sendto(
            json.dumps(request).encode("utf-8"),
            (SERVICE_HOST, SERVICE_PORT)
        )

        data, address = sock.recvfrom(4096)

        response = json.loads(data.decode("utf-8"))

        return response

    except (socket.timeout, OSError, ValueError):

        return None

    finally:
        sock.close()


def main():

    with open(AUDIT_FILE, "w", encoding="utf-8") as file:
        file.write("SCENARIO 1: FALSE FAILOVER AUDIT\n")
        file.write("===============================\n\n")

    log("Starting false-failover assessment")

    log("Checking primary availability")

    response = check_primary()

    if response is None:

        log("FAIL: Primary is not responding")
        return

    if response.get("node") == "primary":

        log("PASS: Primary is still responding")

        log(
            f"Primary state: {response.get('state')}"
        )

    else:

        log(
            f"WARNING: Responding node is "
            f"{response.get('node')}"
        )

    log("Assessment completed")

    print("\nResults saved to audit_report.txt")


if __name__ == "__main__":
    main()
