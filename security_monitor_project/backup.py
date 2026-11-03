import socket
from auth_service import SERVICE_HOST, timestamp, run_active_service
from checkpoint import load_checkpoint

BACKUP_CONTROL_PORT = 5004
BACKUP_HEARTBEAT_PORT = 5005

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

if __name__ == "__main__":
    run_backup()