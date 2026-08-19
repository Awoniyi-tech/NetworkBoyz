import urllib.request, json, os
p_id = [p for p in json.loads(urllib.request.urlopen(urllib.request.Request('http://localhost:3080/v2/projects')).read().decode()) if p['name'] == 'Zero-Touch-Core'][0]['project_id']
nodes = json.loads(urllib.request.urlopen(urllib.request.Request(f'http://localhost:3080/v2/projects/{p_id}/nodes')).read().decode())
console_data = {n['name']: {'host': n['console_host'], 'port': n['console']} for n in nodes if n['console']}
os.makedirs('data', exist_ok=True)
with open('data/console_ports.json', 'w') as f:
    json.dump(console_data, f, indent=2)
print("Updated console_ports.json with hosts and ports.")
