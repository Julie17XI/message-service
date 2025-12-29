import socket
import pickle
import sys
from collections import defaultdict

class Server:
    
    UDP_IP = "127.0.0.1"
    UDP_PORT = 6006
    SERVER_ADDR = (UDP_IP, UDP_PORT)
    
    # create a client socket
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    def __init__(self, validated_users: list[str]):
        self.validated_users = validated_users
        self.online_users = []
        self.client_port_map = defaultdict(list)
        self.bind_socket()
        self.listen_to_message()

    def bind_socket(self):
        self.server_socket.bind(self.SERVER_ADDR)
        print(f"bind_socket: UDP server listening on {self.UDP_IP}:{self.UDP_PORT}")
   
    def listen_to_message(self):
        while True:
            data, addr = self.server_socket.recvfrom(1024)
            print("listen_to_message: loading data.")
            unpickled_data = pickle.loads(data)
            parsed_data = self.parse_message(unpickled_data, addr)

    def parse_message(self, parsed_data, addr):
        if "user_name" in parsed_data.keys():
            print("parse_message: login or logout a user.")
            match parsed_data["mode"]:
                case "login":
                    self.login(parsed_data["user_name"], addr)
                case "logout":
                    self.logout(parsed_data["user_name"], addr)
        else:
            print("parse_message: calling send_message.")
            self.send_message(parsed_data, addr)
 
    def send_message(self, data, addr):
        sender = data["sender"]
        receiver = data["receiver"]
        receiver_addrs = self.get_receiver_addrs(receiver)
        message = data["message"]
        print(f"send_message: {sender} sends a message to {receiver}. The message says {message}")

        if not self.validate_user(sender):
            payload_to_sender = {"message": f"{sender} is not a valid user"}
        elif not self.validate_user(receiver):
            payload_to_sender = {"message": f"{receiver} is not a valid user"}
        else:
            payload_to_receiver = {"sender": sender, "message": message}
            print("send_message: preping payload...")
            serialized_payload_to_receiver = pickle.dumps(payload_to_receiver)
            if receiver_addrs is not None:
                print(f"send_message: sending messages to every device of {receiver}...")
                for receiver_addr in receiver_addrs:
                    print(f"send_message:sending message to {receiver_addr}")
                    self.send_message_to_receiver(serialized_payload_to_receiver, receiver_addr)
            payload_to_sender = {"message": message, "sender":sender}        

        serialized_payload_to_sender = pickle.dumps(payload_to_sender)
        print(f"send_message: sending response to {addr}")
        self.server_socket.sendto(serialized_payload_to_sender, addr)

    def get_receiver_addrs(self, receiver_name):
        if receiver_name in self.client_port_map.keys():
            return self.client_port_map[receiver_name]     
        return None

    def send_message_to_receiver(self, serialized_payload, addr):
        print(f"receiver_addr: {addr}")
        self.server_socket.sendto(serialized_payload, addr)

    def login(self, user_name, addr):
        print(f"{user_name} from {addr}")
        if self.validate_user(user_name):
            # log in the user
            if user_name not in self.client_port_map.keys():
                self.client_port_map[user_name].append(addr)
                payload = {"status": "success"}
                 
            # check if the user has already logged in from this device
            elif addr in self.client_port_map[user_name]:
                payload = {"status": "fail"}

            # log in the user from a different device
            else:
                self.client_port_map[user_name].append(addr) 
                payload = {"status": "success"}

            serialized_payload = pickle.dumps(payload) 
            self.server_socket.sendto(serialized_payload, addr)
    
    def validate_user(self,name):
        return name in self.validated_users
        

    def logout(self, user_name, addr):
        # log out the user from the device
        self.client_port_map[user_name].remove(addr)
        if len(self.client_port_map[user_name]) == 0:
           del self.client_port_map[user_name]
        payload = {"status": "success"}
        serialized_payload = pickle.dumps(payload)
        self.server_socket.sendto(serialized_payload, addr)



server = Server(["xi", "eric"])

"""
while True:
    data, addr = s.recvfrom(1204)
    request_name = data.decode('utf-8') 
    if request_name in validated_users and request_name not in user_port_map.keys():
        online_users.append((request_name, addr))
        confirm_message = f"{request_name}, logged in!"
        online_users_literals = [f"{item[0]} ({item[1]})" for item in online_users]
        online_list = " & ".join(online_users_literals)
        user_port_map[request_name] = addr
         = {"response" : confirm_message, "online_users" : online_list}
        serialized_data = pickle.dumps(multiple_messages)
        s.sendto(serialized_data, addr)
        print(f"{request_name} from {addr} logged in!")
    elif request_name in user_port_map.keys():
        response_message = pickle.dumps(f"{request_name} already logged in!")
        s.sendto(response_message, addr)
    else:
        response_message = pickle.dumps("User doesn't exist. Please register.")
        s.sendto(response_message, addr)     
"""
"""
client                                         server
create socket
log in with user name                          validate and record the port number for this user name
get online users list                          update and broadcast the list of online users
wait for input (receiver and message)          send the message to the receiver
listen to the server                           
"""


server = Server(["xi", "eric"])


