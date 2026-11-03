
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
            "Waiting for activation on port 5004",
            flush=True
        )

        while True:

            data, address = control_sock.recvfrom(1024)

            if data == b"ACTIVATE":

                print(
                    f"[{timestamp()}] "
                    "Backup activation received",
                    flush=True
                )

                break

    except OSError as error:

        print(
            f"[{timestamp()}] Control socket error: {error}",
            flush=True
        )

        return

    finally:
        control_sock.close()

    # Verify and restore checkpoint
    try:

        print(
            f"[{timestamp()}] Verifying checkpoint integrity...",
            flush=True
        )

        state = load_checkpoint()

        print(
            f"[{timestamp()}] "
            f"Checkpoint restored: {state}",
            flush=True
        )

    except (RuntimeError, OSError, ValueError) as error:

        print(
            f"[{timestamp()}] "
            f"SECURITY ALERT: Checkpoint rejected: {error}",
            flush=True
        )

        print(
            f"[{timestamp()}] "
            "FAILOVER ABORTED: Backup will not start "
            "with unverified state.",
            flush=True
        )

        return

    # Only start service after successful verification
    try:

        run_active_service(
            "backup",
            BACKUP_HEARTBEAT_PORT,
            state
        )

    except OSError as error:

        print(
            f"[{timestamp()}] Backup startup failed: {error}",
            flush=True
        )


if __name__ == "__main__":
    run_backup()
