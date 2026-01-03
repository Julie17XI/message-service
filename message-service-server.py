import argparse
import socket
import pickle
from collections import defaultdict

class Server:
    
    UDP_IP = "127.0.0.1"
    UDP_PORT = 6006
    SERVER_ADDR = (UDP_IP, UDP_PORT)
    
    # create a client socket
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    def __init__(self, validated_users: list[str]):
        self.validated_users = validated_users
        self.client_port_map = defaultdict(list)
        self.bind_socket()
        self.get_request()

    def bind_socket(self):
        self.server_socket.bind(self.SERVER_ADDR)
        print(f"UDP server listening on self.SERVER_ADDR")
   
    def get_request(self):
        while True:
            data, addr = self.server_socket.recvfrom(1024)
            unpickled_data = pickle.loads(data)
            parsed_data = self.parse_request(unpickled_data, addr)

    def parse_request(self, parsed_data, addr):
        print(f"request from {addr}")
        if "user_name" in parsed_data.keys():
            match parsed_data["mode"]:
                case "login":
                    self.login(parsed_data["user_name"], addr)
                case "logout":
                    self.logout(parsed_data["user_name"], addr)
        else:
            self.send_message(parsed_data)
 
    def send_message(self, data):
        sender = data["sender"]
        receiver = data["receiver"]
        receiver_addrs = self.get_receiver_addrs(receiver)
        message = data["message"]

        if not self.validate_user(sender):
            payload_to_sender = {"message": f"{sender} is not a valid user"}
        elif not self.validate_user(receiver):
            payload_to_sender = {"message": f"{receiver} is not a valid user"}
        else:
            payload_to_receiver = {"sender": sender, "message": message}
            serialized_payload_to_receiver = pickle.dumps(payload_to_receiver)
            if receiver_addrs is not None:
                for receiver_addr in receiver_addrs:
                    print(f"sending message to {receiver_addr}")
                    self.send_message_to_receiver(serialized_payload_to_receiver, receiver_addr)

    def get_receiver_addrs(self, receiver_name):
        if receiver_name in self.client_port_map.keys():
            return self.client_port_map[receiver_name]     
        return None

    def send_message_to_receiver(self, serialized_payload, addr):
        self.server_socket.sendto(serialized_payload, addr)

    def login(self, user_name, addr):
        print(f"login: {user_name} from {addr}")
        if self.validate_user(user_name):
            # log in the user
            if user_name not in self.client_port_map.keys():
                self.client_port_map[user_name].append(addr)
                payload = {"mode": "login", "status": "success"}
                 
            # check if the user has already logged in from this device
            elif addr in self.client_port_map[user_name]:
                payload = {"mode": "login", "status": "fail"}

            # log in the user from a different device
            else:
                self.client_port_map[user_name].append(addr) 
                payload = {"mode":"login", "status": "success"}

            serialized_payload = pickle.dumps(payload) 
            self.server_socket.sendto(serialized_payload, addr)
    
    def validate_user(self,name):
        return name in self.validated_users

    def logout(self, user_name, addr):
        print(f"logout: {user_name} from {addr}")
        for addr in self.client_port_map[user_name]:
            print(f"{user_name} addr: {addr}")

        self.client_port_map[user_name].remove(addr)
        if len(self.client_port_map[user_name]) == 0:
           del self.client_port_map[user_name]
        payload = {"mode": "logout", "status": "success"}
        serialized_payload = pickle.dumps(payload)
        self.server_socket.sendto(serialized_payload, addr)

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--clients", type=str, nargs='+')
    return parser.parse_args()

def main(args):
    server = Server(args)

if __name__ == "__main__":
    args = parse_args()
    main(args.clients)

