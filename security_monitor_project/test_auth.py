import socket
import json

SERVER = ("127.0.0.1", 5002)

request = {
    "username": "alice",
    "password": "password123"
}

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
    sock.settimeout(2)

    sock.sendto(json.dumps(request).encode("utf-8"), SERVER)

    try:
        data, _ = sock.recvfrom(4096)
        print(json.dumps(json.loads(data.decode("utf-8")), indent=2))
    except socket.timeout:
        print("No response: the service may have crashed.")
