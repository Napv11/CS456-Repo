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

    control_sock.bind(
        (SERVICE_HOST, BACKUP_CONTROL_PORT)
    )

    print(f"[{timestamp()}] Warm standby is READY")
    print(
        f"Waiting for activation on port "
        f"{BACKUP_CONTROL_PORT}"
    )

    try:
        while True:
            data, _ = control_sock.recvfrom(1024)

            if data == b"ACTIVATE":
                print(
                    f"[{timestamp()}] "
                    "Backup activation received"
                )
                break

    finally:
        control_sock.close()

    # Restore the previous primary's state.
    try:
        state = load_checkpoint()

    except RuntimeError as error:
        print(
            f"[{timestamp()}] "
            f"CRITICAL: {error}"
        )
        print(
            f"[{timestamp()}] "
            "Backup promotion aborted."
        )
        return

    print(
        f"[{timestamp()}] "
        f"Restored checkpoint: {state}"
    )

    print(
        f"[{timestamp()}] "
        "SERVICE RESTORED: Backup is active"
    )

    run_active_service(
        "backup",
        BACKUP_HEARTBEAT_PORT,
        state
    )


if __name__ == "__main__":
    run_backup()
