# Hardware

I run the lab on one compact Proxmox machine. A separate gateway and access point handle the network. This lets me restart the compute host without taking down Wi-Fi.

| Role | Hardware | What I use it for |
| --- | --- | --- |
| Proxmox host | HP Elite Mini 800 G9, Intel Core i5-12500T, 32 GB RAM | Runs the virtual machines and containers for automation, applications, CI, and site builds. |
| Local storage | 256 GB SK hynix PC801 and 2 TB Samsung 970 EVO Plus NVMe SSDs | Store the host system and local guest data. |
| Network gateway | UniFi Cloud Gateway Fiber | Routes traffic and applies network policies. |
| Wireless access | UniFi U7 Pro XGS | Provides Wi-Fi for clients and devices. |

Guest boundaries let me update or recover services independently. The guests still share a host and local storage. I keep an offsite copy to cover failures that take out both the host and its local backups. [Backup and restore guide](backups.md)

See the [architecture](architecture.md) for guest roles and [rebuild order](rebuild-order.md) for the checks I would run on replacement hardware.
