import sys
import socket
import pickle
import asyncio

class Client:
    UDP_IP = "127.0.0.1"
    UDP_PORT = 6006
    SERVER_ADDR = (UDP_IP, UDP_PORT)

    # create a client socket
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    def __init__(self, user_name: str):
        self.name = user_name
        self.queue = asyncio.Queue()
        self.loggedin = False
        #self.connect_server()
        
    async def start(self):
        print("Asyncio started!")
        await asyncio.gather(self.listen_to_message(), self.consumer(), self.listen_to_input())

    def connect_server(self) -> None:
        self.client_socket.connect(self.SERVER_ADDR)

    async def consumer(self):
        print("consumer: started!")
        while self.loggedin:
            print("client: consuming message")
            payload = await self.queue.get()
            print(f"client: get the message from queue--{payload}")
            if "sender" in payload:
                print(f"{payload['sender']}: {payload['message']}")

    async def listen_to_message(self):
        while self.loggedin:
            data, addr = self.client_socket.recvfrom(1024)
            unpickled_data = pickle.loads(data)
            print(f"listen_to_message: queue = {self.queue}")
            await self.queue.put(unpickled_data)
            print(f"listen_to_message: queue = {self.queue}")

    async def listen_to_input(self):
        while True:
            self.prompt()
            input = sys.stdin.readline()
            result = await self.parse_input(input)

    async def get_response(self, payload):
        print("get_response: sending message to server.") 
        self.client_socket.sendto(payload, self.SERVER_ADDR)
        try:
            self.client_socket.settimeout(5)
            data, addr = self.client_socket.recvfrom(1024)
            unpickled_data = pickle.loads(data)
            print(f"get_response: Received response: '{unpickled_data}' from {addr}")
            return {'status': 'success'}
        except socket.timeout:
            print("get_response: No response received from server within timeout period.")
            return {'status': 'fail'}

    async def login(self) -> None:
        user_name = self.name
        payload = pickle.dumps({"user_name": user_name, "mode": "login"})
        response = await self.get_response(payload)
        print(f"{response=}")
        if response['status'] == "success":
            self.loggedin = True 
        print(f"{self.loggedin} = ")

    async def logout(self, name):
        payload = pickle.dumps({"user_name": name, "mode": "logout"})
        response =  await self.get_response(payload)
        if response['status'] == "success":
            self.loggedin = False

    def prompt(self):
        sys.stdout.write("% ")
        sys.stdout.flush()

    async def parse_input(self, input):
        line = input.strip()
        if line.lower() == "exit":
            self.logout(self.name)
        else:
            members = line.split()
            if len(members) < 2:
                print("parse_input: Bad input! Enter message and the user name of the receiver.")
            else:
                message, receiver = list(members)
                print("parse_input: success.")
                await self.send_message(message, receiver)            

    async def send_message(self, message, receiver):
        print("send_message: preping payload...")
        payload = pickle.dumps({"message": message, "sender": self.name, "receiver": receiver})
        await self.get_response(payload)
      
eric = Client("eric")
asyncio.run(eric.login())
asyncio.run(eric.start())
"""
client                                         server
create socket
log in with user name                          validate and record the port number for this user name
get online users list                          update and broadcast the list of online users                           
wait for input (receiver and message)          send the message to the receiver
listen to the server                          
"""
