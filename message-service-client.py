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
        
eric = Client("Eric")

"""
client                                         server
create socket
log in with user name                          validate and record the port number for this user name
get online users list                          update and broadcast the list of online users                           
wait for input (receiver and message)          send the message to the receiver
listen to the server                          
"""
