import socket
import argparse
import pickle

UDP_IP = "127.0.0.1"
UDP_PORT = 6006

def send_message(sender: str, receiver: str, message: str):
    pass

if __name__ == "__main__":
    
    parser = argparse.ArgumentParser()
    parser.add_argument("--name")
    parser.add_argument("--receiver")
    parser.add_argument("--content")
    args = parser.parse_args()

    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    message = {"name" : args.name, "message" : args.content, "receiver" : args.receiver}

    s.sendto(pickle.dumps(message), (UDP_IP, UDP_PORT)) 

    print(f"Sent message from {message["name"]} to {message["receiver"]}")

    data, addr = s.recvfrom(1204)
    
    deserialized_data = pickle.loads(data) 
    if isinstance(deserialized_data, str):
        print(deserialized_data)
    else:
        print(f"Received response: {deserialized_data["response"]} from {addr}")
        print(f"Online users: {deserialized_data["online_users"]}")

    
