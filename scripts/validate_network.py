import json
from netmiko import ConnectHandler

# ANSI Escape codes for bold colors
GREEN = '\033[1;92m'
RED = '\033[1;91m'
RESET = '\033[0m'

def validate_router(router_name, host, port):
    device = {
        'device_type': 'cisco_ios_telnet',
        'host': host,
        'port': port,
        'username': '',
        'password': '',
        'secret': '',
    }
    
    print(f"\n--- Validating {router_name} ({host}:{port}) ---")
    try:
        net_connect = ConnectHandler(**device)
        net_connect.enable()
        
        all_passed = True
        
        # 1. Validate IS-IS
        print(f"Checking IS-IS Adjacencies...")
        # Note: Some older IOS images might not parse perfectly with TextFSM for IS-IS, 
        # so we will use TextFSM but fallback to raw text parsing if it fails.
        isis_output = net_connect.send_command("show isis neighbors", use_textfsm=True)
        
        if isinstance(isis_output, list) and len(isis_output) > 0:
            for neighbor in isis_output:
                state = neighbor.get('state', '').upper()
                system_id = neighbor.get('system_id', 'Unknown')
                if state == 'UP':
                    print(f"  {GREEN}[PASS]{RESET} IS-IS Neighbor {system_id} is UP.")
                else:
                    print(f"  {RED}[FAIL]{RESET} IS-IS Neighbor {system_id} is in state {state}!")
                    all_passed = False
        else:
            # Fallback for text parsing if ntc-templates doesn't match the specific IOU version
            raw_isis = net_connect.send_command("show isis neighbors")
            if "UP" in raw_isis:
                print(f"  {GREEN}[PASS]{RESET} IS-IS Adjacencies found in UP state.")
            else:
                print(f"  {RED}[FAIL]{RESET} No IS-IS Adjacencies found or parsed correctly!")
                all_passed = False

        # 2. Validate BGP
        print(f"Checking BGP Peering...")
        bgp_output = net_connect.send_command("show ip bgp summary", use_textfsm=True)
        
        if isinstance(bgp_output, list) and len(bgp_output) > 0:
            for peer in bgp_output:
                bgp_neigh = peer.get('bgp_neighbor', 'Unknown')
                state = peer.get('state_or_prefixes_received', '')
                
                # In Cisco, if state_or_prefixes_received is a number, the session is Established.
                if state.isdigit():
                    print(f"  {GREEN}[PASS]{RESET} BGP Peer {bgp_neigh} is Established (Prefixes: {state}).")
                else:
                    print(f"  {RED}[FAIL]{RESET} BGP Peer {bgp_neigh} is NOT Established (State: {state}).")
                    all_passed = False
        else:
            print(f"  {RED}[FAIL]{RESET} No BGP peers found or failed to parse!")
            all_passed = False
            
        net_connect.disconnect()
        return all_passed

    except Exception as e:
        print(f"{RED}[ERROR]{RESET} Failed to connect or validate {router_name}: {e}")
        return False

def main():
    print("Starting Post-Deployment Validation Pipeline...")
    with open('data/console_ports.json') as f:
        console_data = json.load(f)
        
    edge_routers = ['Edge1', 'Edge2']
    total_success = True
    
    for router in edge_routers:
        if router in console_data:
            c_info = console_data[router]
            if not validate_router(router, c_info['host'], c_info['port']):
                total_success = False
        else:
            print(f"{RED}[ERROR]{RESET} {router} not found in console mapping.")
            total_success = False
            
    if total_success:
        print(f"\n{GREEN}================================================={RESET}")
        print(f"{GREEN} [SUCCESS] ALL POST-DEPLOYMENT VALIDATIONS PASSED! {RESET}")
        print(f"{GREEN}================================================={RESET}")
    else:
        print(f"\n{RED}================================================={RESET}")
        print(f"{RED} [FAILED] ONE OR MORE VALIDATION CHECKS FAILED! {RESET}")
        print(f"{RED}================================================={RESET}")

if __name__ == '__main__':
    main()
