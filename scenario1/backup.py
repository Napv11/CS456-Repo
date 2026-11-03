
import socket

from auth_service import (
    SERVICE_HOST,
    timestamp,
    run_active_service
)

from checkpoint import load_checkpoint

BACKUP_CONTROL_PORT = 5004
BACKUP_HEARTBEAT_PORT = 5005


def run_backup():

    control_sock = socket.socket(
        socket.AF_INET,
        socket.SOCK_DGRAM
    )

    try:
        control_sock.bind(
            (SERVICE_HOST, BACKUP_CONTROL_PORT)
        )

        print(
            f"[{timestamp()}] Warm standby is READY",
            flush=True
        )

        print(
            f"Waiting for activation on port "
            f"{BACKUP_CONTROL_PORT}",
            flush=True
        )

        while True:

            data, address = control_sock.recvfrom(1024)

            print(
                f"[{timestamp()}] Received: {data!r}",
                flush=True
            )

            if data == b"ACTIVATE":

                print(
                    f"[{timestamp()}] "
                    "Backup activation received",
                    flush=True
                )

                break

    except OSError as error:

        print(
            f"[{timestamp()}] Backup control error: {error}",
            flush=True
        )

        return

    finally:
        control_sock.close()

    # Restore checkpoint
    try:

        print(
            f"[{timestamp()}] Loading checkpoint...",
            flush=True
        )

        state = load_checkpoint()

        print(
            f"[{timestamp()}] "
            f"Restored checkpoint: {state}",
            flush=True
        )

    except (RuntimeError, OSError, ValueError) as error:

        print(
            f"[{timestamp()}] "
            f"RESTORATION FAILED: {error}",
            flush=True
        )

        return

    # Start backup service
    try:

        print(
            f"[{timestamp()}] Starting backup service...",
            flush=True
        )

        run_active_service(
            "backup",
            BACKUP_HEARTBEAT_PORT,
            state
        )

    except OSError as error:

        print(
            f"[{timestamp()}] "
            f"BACKUP STARTUP FAILED: {error}",
            flush=True
        )


if __name__ == "__main__":
    run_backup()
