from netmiko import ConnectHandler
import time

device = {
    'device_type': 'cisco_ios_telnet',
    'host': '127.0.0.1',
    'port': 5000,
    'username': '',
    'password': '',
    'secret': '',
    'session_log': 'telnet_r1.log',
    'fast_cli': False
}

print("Attempting to connect to R1 on port 5000...")
try:
    net_connect = ConnectHandler(**device)
    print("Connected successfully!")
    prompt = net_connect.find_prompt()
    print(f"Prompt: {prompt}")
    net_connect.disconnect()
except Exception as e:
    print(f"Failed to connect: {e}")
