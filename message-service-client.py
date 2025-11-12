import sys
import socket
import pickle

class Client:
    UDP_IP = "127.0.0.1"
    UDP_PORT = 6006
    SERVER_ADDR = (UDP_IP, UDP_PORT)

    # create a client socket
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    def __init__(self, user_name: str):
        self.name = user_name
        #self.connect_server()
       
    def connect_server(self) -> None:
        self.client_socket.connect(self.SERVER_ADDR)

    def get_response(self, payload):
        self.client_socket.sendto(payload, self.SERVER_ADDR)
        try:
            self.client_socket.settimeout(5)
            data, addr = self.client_socket.recvfrom(1024)
            unpickled_data = pickle.loads(data)
            print(f"Received response: '{unpickled_data["message"]}' from {addr}")
        except socket.timeout:
            print("No response received from server within timeout period.")

    def login(self) -> None:
        user_name = self.name
        payload = pickle.dumps({"user_name": user_name, "mode": "login"})
        self.get_response(payload)

    def listen_to_input(self):
        while True:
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
        payload = pickle.dumps({"user_name": name, "mode": "logout"})
        self.get_response(payload)
  
    def send_message(self, message, receiver):
        payload = pickle.dumps({"message": message, "sender": self.name, "receiver": receiver})
        self.get_response(payload)
      
xi = Client("xi")
xi.login()
xi.listen_to_input()
"""
client                                         server
create socket
log in with user name                          validate and record the port number for this user name
get online users list                          update and broadcast the list of online users                           
wait for input (receiver and message)          send the message to the receiver
listen to the server                          
"""
