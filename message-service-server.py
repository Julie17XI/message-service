import socket
import pickle

UDP_IP = "127.0.0.1"
UDP_PORT = 6006

s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.bind((UDP_IP, UDP_PORT))
print(f"UDP server listening on {UDP_IP}:{UDP_PORT}")

validated_users = ['Xi', 'Eric']
online_users = []
user_port_map = {}

while True:
    data, addr = s.recvfrom(1204)
    request_name = data.decode('utf-8') 
    if request_name in validated_users and request_name not in user_port_map.keys():
        online_users.append((request_name, addr))
        confirm_message = f"{request_name}, logged in!"
        online_users_literals = [f"{item[0]} ({item[1]})" for item in online_users]
        online_list = " & ".join(online_users_literals)
        user_port_map[request_name] = addr
        multiple_messages = {"response" : confirm_message, "online_users" : online_list}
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
 
