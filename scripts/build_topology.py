import urllib.request
import urllib.error
import json
import time
import os

BASE_URL = "http://localhost:3080/v2"

def request(method, path, data=None):
    url = BASE_URL + path
    req = urllib.request.Request(url, method=method)
    if data:
        data_bytes = json.dumps(data).encode('utf-8')
        req.add_header('Content-Type', 'application/json')
        req.data = data_bytes
    try:
        response = urllib.request.urlopen(req)
        data = response.read()
        if data:
            return json.loads(data.decode('utf-8'))
        return {}
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8')
        print(f"HTTPError {e.code}: {body}")
        raise

def main():
    print("Fetching templates...")
    templates = request('GET', '/templates')
    router_temp = next((t for t in templates if t['name'] == 'L3 Router'), None)
    switch_temp = next((t for t in templates if t['name'] == 'L2 Switch'), None)

    if not router_temp or not switch_temp:
        raise Exception("L3 Router or L2 Switch template not found")

    proj_name = "Zero-Touch-Core"
    projects = request('GET', '/projects')
    project = next((p for p in projects if p['name'] == proj_name), None)

    if project:
        print(f"Project '{proj_name}' already exists. Deleting it...")
        request('DELETE', f"/projects/{project['project_id']}")
        time.sleep(3)

    print(f"Creating Project '{proj_name}'...")
    project = request('POST', '/projects', {'name': proj_name})
    p_id = project['project_id']

    nodes_info = [
        {'name': 'R1', 'type': 'router', 'x': 0, 'y': -100},
        {'name': 'R2', 'type': 'router', 'x': 200, 'y': -100},
        {'name': 'R3', 'type': 'router', 'x': 200, 'y': 100},
        {'name': 'R4', 'type': 'router', 'x': 0, 'y': 100},
        {'name': 'SW1', 'type': 'switch', 'x': -200, 'y': -100},
        {'name': 'SW2', 'type': 'switch', 'x': 400, 'y': 100},
        {'name': 'Edge1', 'type': 'router', 'x': 0, 'y': -300},
        {'name': 'Edge2', 'type': 'router', 'x': 200, 'y': 300},
        {'name': 'ISP1', 'type': 'router', 'x': 0, 'y': -500},
        {'name': 'ISP2', 'type': 'router', 'x': 200, 'y': 500}
    ]

    print("Creating Nodes...")
    nodes_by_name = {}
    for cfg in nodes_info:
        t_id = router_temp['template_id'] if cfg['type'] == 'router' else switch_temp['template_id']
        node = request('POST', f'/projects/{p_id}/templates/{t_id}', {
            'name': cfg['name'],
            'x': cfg['x'],
            'y': cfg['y']
        })
        nodes_by_name[cfg['name']] = node

    # To connect them dynamically, we keep track of which ports are used
    port_counters = {name: 0 for name in nodes_by_name}

    def get_next_port(node_name):
        node = nodes_by_name[node_name]
        idx = port_counters[node_name]
        port = node['ports'][idx]
        port_counters[node_name] += 1
        return port['adapter_number'], port['port_number']

    links_to_make = [
        ('R1', 'R2'),
        ('R2', 'R3'),
        ('R3', 'R4'),
        ('R4', 'R1'),
        ('SW1', 'R1'),
        ('SW2', 'R3'),
        ('Edge1', 'R1'),
        ('Edge2', 'R3'),
        ('Edge1', 'ISP1'),
        ('Edge2', 'ISP2')
    ]

    print("Creating Links...")
    for src, dst in links_to_make:
        src_adp, src_port = get_next_port(src)
        dst_adp, dst_port = get_next_port(dst)
        
        request('POST', f'/projects/{p_id}/links', {
            'nodes': [
                {'node_id': nodes_by_name[src]['node_id'], 'adapter_number': src_adp, 'port_number': src_port},
                {'node_id': nodes_by_name[dst]['node_id'], 'adapter_number': dst_adp, 'port_number': dst_port}
            ]
        })

    print("Starting all nodes...")
    request('POST', f'/projects/{p_id}/nodes/start')
    
    # Wait for nodes to start and acquire console ports
    time.sleep(3)

    console_ports = {}
    updated_nodes = request('GET', f'/projects/{p_id}/nodes')
    for node in updated_nodes:
        if node['console']:
            console_ports[node['name']] = node['console']

    os.makedirs('data', exist_ok=True)
    with open('data/console_ports.json', 'w') as f:
        json.dump(console_ports, f, indent=2)

    print("Topology successfully built!")
    print(f"Console ports mapped to data/console_ports.json: {console_ports}")

if __name__ == '__main__':
    main()
