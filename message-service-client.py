import argparse
import socket
import pickle
import asyncio
from prompt_toolkit import PromptSession
from prompt_toolkit.patch_stdout import patch_stdout

class UDPClientProtocol:
    def __init__(self, queue, message, on_con_lost, login_future=None, logout_future=None):
        self.queue = queue
        self.on_con_lost = on_con_lost
        self.transport = None
        self.login_future = login_future
        self.logout_future = logout_future
   
    def connection_made(self, transport):
        self.transport = transport

    def datagram_received(self, data, addr):
        unpickled_data = pickle.loads(data)
        print(unpickled_data)
        if "mode" in unpickled_data and unpickled_data["mode"] == "login":
            if unpickled_data["status"] == "success":
                self.login_future.set_result(True)
        elif "mode" in unpickled_data and unpickled_data["mode"] == "logout":
            if unpickled_data["status"] == "success":
                self.logout_future.set_result(True)
        else:
            self.queue.put_nowait(unpickled_data)
           
    def error_received(self, exc):
        print(f"Error received: {exc}")

    def connection_lost(self, exc):
        print("Connection closed")
        self.on_con_lost.set_result(True)
        
class Client:
    def __init__(self, user_name: str):
        self.name = user_name
        self.loggedin = False
        self.do_logout = False
        self.session = PromptSession()
        self.queue = asyncio.Queue()
    
    async def processor(self):
        try:
            while True:
                payload = await self.queue.get()
                await self.process_payload(payload)
                if self.do_logout == True:
                    break
        finally:
            return

    async def process_payload(self, payload):
        if "message" in payload:
            print(f"{payload["sender"]}: {payload["message"]}")

    async def login(self, loop, transport, login_future):
        login_request = {"user_name": self.name, "mode": "login"}
        print("sending login request")
        transport.sendto(pickle.dumps(login_request))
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

    async def send_request(self, loop, transport):
        try:
            while self.loggedin:
                parsed_request = await self.get_request_from_prompt(loop)
                transport.sendto(pickle.dumps(parsed_request))
        finally:
            return

    async def logout(self, logout_future):
        await logout_future
        print(f"logout_future: {logout_future.result()}")
        if logout_future.result():
            self.loggedin = False
            self.do_logout = True


# only create datagram endpoint once, move transport and protocol outside of login, logout, and sendrequest, and pass them in as arguments.
async def main(user):
    UDP_IP = "127.0.0.1"
    UDP_PORT = 6006
    SERVER_ADDR = (UDP_IP, UDP_PORT)

    loop = asyncio.get_running_loop()
    on_con_lost = loop.create_future()
    login_future = asyncio.Future(loop=loop)
    logout_future = asyncio.Future(loop=loop)
    transport, protocol = await loop.create_datagram_endpoint(
        lambda: UDPClientProtocol(user.queue, None, on_con_lost, login_future=login_future, logout_future=logout_future), 
        remote_addr = SERVER_ADDR
    )

    task_login = asyncio.create_task(user.login(loop, transport, login_future)) 
    await task_login
    other_tasks = asyncio.gather(user.processor(), user.send_request(loop, transport))
    logout_task = asyncio.create_task(user.logout(logout_future))
    await logout_task
    other_tasks.cancel()
    try:
        await other_tasks
    except asyncio.CancelledError:
        print(f"Logged out!")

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



