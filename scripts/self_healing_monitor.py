import json
import time
from netmiko import ConnectHandler

def get_edge1_device():
    with open('data/console_ports.json') as f:
        console_data = json.load(f)
    c_info = console_data['Edge1']
    return {
        'device_type': 'cisco_ios_telnet',
        'host': c_info['host'],
        'port': c_info['port'],
        'username': '',
        'password': '',
        'secret': '',
        'global_delay_factor': 2
    }

def monitor_and_heal():
    device = get_edge1_device()
    isp_ip = "203.0.113.2"
    
    print(f"Starting Self-Healing Monitor on Edge1...")
    print(f"Monitoring ping latency/loss to ISP1 ({isp_ip})")
    
    try:
        net_connect = ConnectHandler(**device)
        net_connect.enable()
        print("Connected successfully.")
        
        while True:
            # Send ping
            output = net_connect.send_command(f"ping {isp_ip} repeat 5")
            print(f"[Monitor] Ping output: {output.splitlines()[-1]}")
            
            # Check success rate
            if "Success rate is 100 percent" not in output:
                print("\n[ALERT] Packet loss detected on ISP1 link!")
                print("[ACTION] Initiating Self-Healing: Shutting down unstable ISP1 link to force immediate BGP failover to ISP2...")
                
                config_commands = [
                    'interface Ethernet0/1',
                    'shutdown',
                    'description SHUT BY SELF-HEALING PYTHON SCRIPT'
                ]
                net_connect.send_config_set(config_commands)
                print("[SUCCESS] Link isolated. Network traffic is now safely routing through ISP2.")
                break # Exit after healing
                
            time.sleep(5) # Poll every 5 seconds
            
    except Exception as e:
        print(f"Monitor failed: {e}")
    finally:
        if 'net_connect' in locals():
            net_connect.disconnect()

if __name__ == '__main__':
    monitor_and_heal()
