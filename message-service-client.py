import sys
import socket
import pickle

class Client:
    local_ip = "127.0.0.1"
    local_port = 6006
    server_address = (local_ip, local_port)

    # create a client socket
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    def __init__(self, user_name: str):
        self.name = user_name
        self.connect_server()
        self.login(user_name)
    
    def connect_server(self) -> None:
        self.client_socket.connect(self.server_address)

    def login(self, user_name: str) -> None:
        message = user_name
        self.client_socket.send(message.encode('utf-8'))
        self.get_response()
    
    def get_response(self):
        data, server = self.client_socket.recvfrom(1024)
        unpickled_data = pickle.loads(data)
        print(f"{unpickled_data}") 
   
    def listen_to_input(self):
        self.prompt()
        input = sys.stdin.readline()
        result = self.parse_input(input)
        
    def prompt(self):
        sys.stdout.write("% ")
        sys.stdout.flush()

    def parse_input(self, input):
        if input.lower() == "exit":
            self.logout(self.name)
        else:
            line = input.strip()
            members = line.split()
            if len(members) != 2:
                print("Bad input! Enter message and the user name of the receiver.")
            else:
                message, receiver = list(members)
                self.send_message(message, receiver)            

    def logout(self, name):
        payload = pickle.dumps(name)
        self.client_socket.sendto(payload, server_address)
        try:
            self.client_socket.settimeout(5)
            data, addr = self.client_socket.recvfrom(1024)
            unpickled_data = pickle.loads(data)
            print(f"Received response: '{unpickled_data["response"]}' from {addr}")
        except socket.timeout:
            print("No response received from server within timeout period.")
    
    def send_message(self, message, receiver):
        payload = pickle.dumps({"message": message, "sender": self.name, "receiver": receiver})
        self.client_socket.sendto(payload, server_address)
        try:
             self.client_socket.settimeout(5)
             data, addr = self.client_socket.recvfrom(1024)
             unpickled_data = pickle.loads(data)
             print(f"Receive response: '{unpickled_data["response"] from {addr}")
        except socket.timeout:
             print("No response received from server within timeout period.")

     
xi = Client("Xi")

"""
client                                         server
create socket
log in with user name                          validate and record the port number for this user name
get online users list                          update and broadcast the list of online users                           
wait for input (receiver and message)          send the message to the receiver
listen to the server                          
"""
