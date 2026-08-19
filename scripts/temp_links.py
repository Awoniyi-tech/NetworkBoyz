import urllib.request, json
req = urllib.request.Request('http://localhost:3080/v2/projects')
data = json.loads(urllib.request.urlopen(req).read().decode('utf-8'))
p_id = [p for p in data if p['name'] == 'Zero-Touch-Core'][0]['project_id']
req2 = urllib.request.Request(f'http://localhost:3080/v2/projects/{p_id}/links')
links = json.loads(urllib.request.urlopen(req2).read().decode('utf-8'))
nodes_req = urllib.request.Request(f'http://localhost:3080/v2/projects/{p_id}/nodes')
nodes = {n['node_id']: n for n in json.loads(urllib.request.urlopen(nodes_req).read().decode('utf-8'))}

for l in links:
    n1 = nodes[l['nodes'][0]['node_id']]
    p1 = l['nodes'][0]
    n2 = nodes[l['nodes'][1]['node_id']]
    p2 = l['nodes'][1]
    
    port1_name = [p['name'] for p in n1['ports'] if p['adapter_number'] == p1['adapter_number'] and p['port_number'] == p1['port_number']][0]
    port2_name = [p['name'] for p in n2['ports'] if p['adapter_number'] == p2['adapter_number'] and p['port_number'] == p2['port_number']][0]
    print(f"{n1['name']} {port1_name} <---> {n2['name']} {port2_name}")
