import socket
import pickle

UDP_IP = "127.0.0.1"
UDP_PORT = 6006

s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.bind((UDP_IP, UDP_PORT))
print(f"UDP server listening on {UDP_IP}:{UDP_PORT}")

validated_users = ['Xi', 'Eric']
online_users = []

while True:
    data, addr = s.recvfrom(1204)
    deserialized = pickle.loads(data) 
    if deserialized["name"] in validated_users and deserialized["receiver"] in validated_users:
        online_users.append(deserialized["name"])
        confirm_message = f"{deserialized["name"]}, sent!"
        online_list = " & ".join(online_users)
        multiple_messages = {"response" : confirm_message, "online_users" : online_list}
        serialized_data = pickle.dumps(multiple_messages)
        s.sendto(serialized_data, addr)
        print(f"{deserialized["name"]} from {addr} to {deserialized["receiver"]} : {deserialized["message"]}")
    else:
        response_message = pickle.dumps("User doesn't exist.")
        s.sendto(response_message, addr)
        

 
