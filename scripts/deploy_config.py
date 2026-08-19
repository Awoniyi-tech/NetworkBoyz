import yaml
import json
from jinja2 import Template
from netmiko import ConnectHandler
import time

def main():
    print("Loading intent and console mapping...")
    with open('data/core_network.yml') as f:
        network_data = yaml.safe_load(f)
        
    with open('data/console_ports.json') as f:
        console_data = json.load(f)
        
    with open('templates/cisco_ios_core.j2') as f:
        template_str = f.read()
    
    j2_template = Template(template_str)
    
    global_vars = network_data.get('global', {})
    
    for router_name, router_vars in network_data.get('routers', {}).items():
        if router_name not in console_data:
            print(f"Skipping {router_name} as it is not in console_data.")
            continue
            
        print(f"\n--- Generating config for {router_name} ---")
        wireless_vars = network_data.get('wireless_profiles', [])
        config_text = j2_template.render(router=router_vars, global_cfg=global_vars, wireless_profiles=wireless_vars)
        config_lines = config_text.splitlines()
        
        c_info = console_data[router_name]
        host = c_info['host']
        port = c_info['port']
        
        device = {
            'device_type': 'cisco_ios_telnet',
            'host': host,
            'port': port,
            'username': '',
            'password': '',
            'secret': '',
            'global_delay_factor': 2, # IOU nodes might be a bit slow
            'session_log': f'telnet_{router_name}.log',
        }
        
        print(f"Connecting to {router_name} via {host}:{port}...")
        try:
            # We connect to the console
            net_connect = ConnectHandler(**device)
            print(f"Successfully connected to {router_name} console.")
            
            # Send few newlines in case it's asleep
            net_connect.write_channel('\r\n\r\n')
            time.sleep(1)
            
            # Check for initial configuration dialog
            output = net_connect.read_channel()
            if "initial configuration dialog" in output:
                print("Answering 'no' to initial configuration dialog...")
                net_connect.write_channel('no\r\n')
                time.sleep(5)
                net_connect.write_channel('\r\n')
                time.sleep(1)
                
            net_connect.enable()
            print(f"Pushing configuration to {router_name}...")
            
            output = net_connect.send_config_set(config_lines)
            print("Config deployed successfully.")
            
            net_connect.save_config()
            net_connect.disconnect()
            
        except Exception as e:
            print(f"Failed to configure {router_name}: {e}")

if __name__ == '__main__':
    main()
