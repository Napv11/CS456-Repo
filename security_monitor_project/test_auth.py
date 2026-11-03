import socket
import json
import time

SERVER = ("127.0.0.1", 5002)

request = {
    "username": "alice",
    "password": "password123"
}

memory_request = {
    "action": "memory"
}

def send(sock, request):
    sock.sendto(json.dumps(request).encode("utf-8"), SERVER)
    data, _ = sock.recvfrom(4096)
    return json.loads(data.decode("utf-8"))

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
    sock.settimeout(2)

    try:
        while True:
            try:
                login = send(sock, request)
                memory = send(sock, memory_request)
                print(f"login: {login['status']} | answered by: {memory['node']} | memory: {memory['state']}")
            except (socket.timeout, ConnectionResetError):
                print("No response: the service may have crashed.")

            time.sleep(1)

    except KeyboardInterrupt:
        print("\nClient stopped")