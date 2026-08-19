import json
from netmiko import ConnectHandler

def run_proofs():
    with open('data/console_ports.json') as f:
        console_data = json.load(f)
        
    print("Gathering Proof from R1 (Core Router)...")
    r1_device = {
        'device_type': 'cisco_ios_telnet',
        'host': console_data['R1']['host'],
        'port': console_data['R1']['port'],
        'username': '',
        'password': '',
        'secret': '',
    }
    
    try:
        net_connect = ConnectHandler(**r1_device)
        net_connect.enable()
        
        with open('proofs.txt', 'w') as f:
            f.write("=== PROOF 1: IS-IS Core Routing (R1) ===\n")
            f.write(net_connect.send_command("show isis neighbors") + "\n\n")
            f.write(net_connect.send_command("show ip route isis") + "\n\n")
            
            f.write("=== PROOF 2: Multicast PIM (R1) ===\n")
            f.write(net_connect.send_command("show ip pim neighbor") + "\n\n")
            
        net_connect.disconnect()
        print("R1 proofs gathered.")
    except Exception as e:
        print(f"Failed R1: {e}")

    print("Gathering Proof from Edge1 (BGP Edge)...")
    edge1_device = {
        'device_type': 'cisco_ios_telnet',
        'host': console_data['Edge1']['host'],
        'port': console_data['Edge1']['port'],
        'username': '',
        'password': '',
        'secret': '',
    }
    
    try:
        net_connect = ConnectHandler(**edge1_device)
        net_connect.enable()
        
        with open('proofs.txt', 'a') as f:
            f.write("=== PROOF 3: BGP Peering (Edge1) ===\n")
            f.write(net_connect.send_command("show ip bgp summary") + "\n\n")
            
        net_connect.disconnect()
        print("Edge1 proofs gathered.")
    except Exception as e:
        print(f"Failed Edge1: {e}")

if __name__ == '__main__':
    run_proofs()
