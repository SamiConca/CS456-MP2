import json
import socket

import argparse

login_attempts = 0

def port_within_range(port):
    return True if port > 1023 and port < 65536 else False

def environment_initialization():
    # Bring global variables into function scope
    global hash_file
    global service_ip
    global service_port
    global sync_ip
    global heartbeat_ip
    global heartbeat_port

    parser = argparse.ArgumentParser(
        description="Bank Website Host service."
    )

    parser.add_argument(
        "--service-ip",
        required=True,
        help="Service IP port"
    )
    parser.add_argument(
        "--service-port",
        required=True,
        type=int,
        help="Port Service will run on."
    )
    parser.add_argument(
        "--hash-file",
        required=True,
        help="Temp hash dump file"
    )

    args = parser.parse_args()

    ports = {
        "Service": args.service_port,
    }

    for name, port in ports.items():
        if not port_within_range(port):
            parser.error(
                f"{name} port must be within the range 1024 through 65535."
            )
    return args

def verify_credentials():
    #TODO
    return
def generate_credentials():
    #TODO
    return
def verify_session_id():
    #TODO
    return

if __name__ == "__main__":
    args = environment_initialization()
    service_ip = args.service_ip
    service_port = args.service_port

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.bind((service_ip, service_port))
        print("Sercive running on Port: ", service_port, " on IP: ", service_ip)
        while True:
                data, addr = sock.recvfrom(1024)
                print(f"Received auth request from {addr}")
                cred = json.loads(data.decode("utf-8"))
                #response = verify_credentials() #TODO
                #sock.sendto(response.encode("utf-8"), addr)

