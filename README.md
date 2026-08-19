# NetworkBoyz

NetworkBoyz is a network automation project designed for Zero-Touch Provisioning (ZTP). It uses Python scripts and the GNS3 API to automatically generate and build a full network topology (including routers, switches, edge routers, and ISPs), create dynamic links between devices, and map console ports, entirely without manual drag-and-drop.

## Features
- **Dynamic Topology Building:** Automatically creates L2 and L3 devices in GNS3.
- **Link Automation:** Connects specific adapters/ports programmatically.
- **Console Mapping:** Automatically starts nodes and maps their console ports for easy access.

## Setup
Ensure the GNS3 server is running on `localhost:3080`.
Run `python scripts/build_topology.py` to auto-build the Zero-Touch-Core project.
