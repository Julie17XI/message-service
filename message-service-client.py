import argparse
import socket
import pickle
import asyncio
from prompt_toolkit import PromptSession
from prompt_toolkit.patch_stdout import patch_stdout

class UDPClientProtocol:
    def __init__(self, queue, message, on_con_lost, login_future):
        self.queue = queue
        self.message = message
        self.on_con_lost = on_con_lost
        self.transport = None
        self.login_future = login_future
   
    def connection_made(self, transport):
        self.transport = transport
        self.transport.sendto(pickle.dumps(self.message))

    def datagram_received(self, data, addr):
        unpickled_data = pickle.loads(data)
        print(unpickled_data)
        if "mode" in unpickled_data and unpickled_data["mode"] == "login":
            if unpickled_data["status"] == "success":
                self.login_future.set_result(True)
        elif "mode" in unpickled_data and unpickled_data["mode"] == "logout":
            if unpickled_data["status"] == "success":
                pass
        else:
            self.queue.put_nowait(unpickled_data)
           
    def error_received(self, exc):
        print(f"Error received: {exc}")

    def connection_lost(self, exc):
        print("Connection closed")
        self.on_con_lost.set_result(True)
        
class Client:
    UDP_IP = "127.0.0.1"
    UDP_PORT = 6006
    SERVER_ADDR = (UDP_IP, UDP_PORT)

    def __init__(self, user_name: str):
        self.name = user_name
        self.loggedin = False
        self.session = PromptSession()
        self.queue = asyncio.Queue()
    
    async def processor(self):
        while True:
            payload = await self.queue.get()
            await self.process_payload(payload)

    async def process_payload(self, payload):
        if "message" in payload:
            print(f"{payload["sender"]}: {payload["message"]}")

    async def login(self, on_con_lost, loop):
        login_request = {"user_name": self.name, "mode": "login"}
        login_future = asyncio.Future(loop=loop)
        transport, protocol = await loop.create_datagram_endpoint(
            lambda: UDPClientProtocol(self.queue, login_request, on_con_lost, login_future),
            remote_addr = self.SERVER_ADDR
        )
        await login_future
        if login_future.result():
            self.loggedin = True

    async def parse_request(self, request, loop):
        line = request.strip()
        if line.lower() == "exit":
            parsed_request = {"user_name": self.name, "mode": "logout"}
        else:
            members = line.split()
            if len(members) < 2:
                print("parse_request: Bad messaging input! Enter message and the user name of the receiver!")
            message, receiver = members
            parsed_request = {"sender": self.name, "message": message, "receiver": receiver}
        return parsed_request

    async def get_request_from_prompt(self, loop):
        request = await self.session.prompt_async("> ")
        parsed_request = await self.parse_request(request, loop)
        return parsed_request

    async def send_request(self, on_con_lost, loop):
        while self.loggedin:
            parsed_request = await self.get_request_from_prompt(loop)
            transport, protocol = await loop.create_datagram_endpoint(
                lambda: UDPClientProtocol(self.queue, parsed_request, on_con_lost, None), 
                remote_addr = self.SERVER_ADDR
            )
# only create datagram endpoint once, move transport and protocol outside of login, logout, and sendrequest, and pass them in as arguments.
async def main(user):
    loop = asyncio.get_running_loop()
    on_con_lost = loop.create_future()
    task_login = asyncio.create_task(user.login(on_con_lost, loop)) 
    await task_login
    await asyncio.gather(user.processor(), user.send_request(on_con_lost, loop))

def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('--client', type=str)
    return parser.parse_args()

def the_main_program(args):
    client_name = args.client
    client = Client(client_name)
    with patch_stdout():
        asyncio.run(main(client))
if __name__ == "__main__":
    args = parse_args()
    the_main_program(args)



