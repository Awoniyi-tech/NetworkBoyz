# NetworkBoyz: Enterprise Zero-Touch Network Automation

NetworkBoyz is a production-grade, end-to-end network automation platform designed for modern enterprise networks. It leverages Python and the GNS3 API for complete Zero-Touch Provisioning (ZTP), eliminating the need for manual topology construction and configuration. 

This project simulates a full-scale corporate network infrastructure, allowing network engineers to automatically deploy, configure, and monitor a robust topology featuring core routers, distribution switches, edge appliances, and ISP gateways.

## 🚀 Key Features

- **Automated Topology Generation (ZTP):** Interacts directly with the GNS3 backend to dynamically provision L2 and L3 devices, draw connections, and start nodes without a single drag-and-drop action.
- **Advanced Enterprise Routing:** Automatically pushes complex configurations to devices including **OSPF** for internal routing and **BGP** for external ISP peering.
- **Security & Traffic Filtering:** Implements robust access control lists (ACLs) and traffic filtering to secure edge routers and internal boundaries.
- **Centralized Monitoring Dashboard:** Provides a unified dashboard for network engineers to proactively monitor network health, track link status, and observe real-time telemetry across the entire infrastructure.
- **Self-Healing & Validation:** Scripts included to automatically validate configurations, test connectivity (Telnet/SSH), and trigger alerts for self-healing operations.

## 🛠️ Technology Stack
- **Languages & Frameworks:** Python, Jinja2 (Templating)
- **Networking APIs:** GNS3 API, Netmiko
- **Protocols Supported:** OSPF, BGP, Telnet, SSH

## ⚙️ Quick Start

Ensure the GNS3 server is running on `localhost:3080`, then run the topology builder:
```bash
python scripts/build_topology.py
```
After the infrastructure spins up, execute the deployment script to push all enterprise configurations and launch the monitoring dashboard.

---
*Built to demonstrate scalable network automation, robust routing, and proactive monitoring for enterprise environments.*
