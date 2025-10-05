#!/usr/bin/env python3
"""
Off-Network Device Discovery Demo
Demonstrates discovering devices NOT connected to your network
"""

from network_discovery import NetworkDiscoveryTool
import os
import sys

def main():
    print("=" * 70)
    print("OFF-NETWORK DEVICE DISCOVERY DEMONSTRATION")
    print("=" * 70)
    print()
    print("This demo shows how to discover devices that are NOT connected")
    print("to your current network using various detection methods:")
    print()
    print("🔍 DISCOVERY METHODS:")
    print("  📶 WiFi Access Points (all networks in range)")
    print("  🔵 Bluetooth Devices (nearby, paired or unpaired)")
    print("  🌐 DNS Infrastructure Enumeration")
    print("  🔗 Cross-Network Scanning")
    print("  📡 Remote Connection Analysis")
    print()
    
    if os.geteuid() != 0:
        print("⚠️  Note: Running without root privileges.")
        print("   Some wireless features may be limited.")
        print("   Run with 'sudo' for full capabilities.")
    else:
        print("✅ Running with root privileges - full capabilities enabled.")
    
    print()
    input("Press Enter to start off-network discovery...")
    print()
    
    # Initialize discovery tool
    discovery = NetworkDiscoveryTool(verbose=True, output_format='console')
    
    print("🚀 PHASE 1: WIRELESS PROXIMITY DISCOVERY")
    print("-" * 50)
    print("Scanning for WiFi networks and Bluetooth devices...")
    print()
    
    # WiFi Discovery
    print("📶 WiFi Network Discovery:")
    wifi_networks = discovery.wifi_discovery()
    
    if wifi_networks:
        print(f"Found {len(wifi_networks)} WiFi networks:")
        for i, network in enumerate(wifi_networks[:10], 1):  # Show first 10
            ssid = network.get('ssid', 'Hidden')
            bssid = network.get('bssid', 'Unknown')
            signal = network.get('signal', 'Unknown')
            channel = network.get('channel', '?')
            encryption = network.get('encryption', 'Open')
            
            print(f"  {i:2d}. SSID: {ssid:20} | BSSID: {bssid:17} | Ch: {channel:2} | Signal: {signal:8} | Enc: {encryption}")
        
        if len(wifi_networks) > 10:
            print(f"     ... and {len(wifi_networks) - 10} more networks")
    else:
        print("  No WiFi networks detected (may need wireless interface or root)")
    
    print()
    
    # Bluetooth Discovery
    print("🔵 Bluetooth Device Discovery:")
    bt_devices = discovery.bluetooth_discovery()
    
    if bt_devices:
        print(f"Found {len(bt_devices)} Bluetooth devices:")
        for i, device in enumerate(bt_devices, 1):
            mac = device.get('mac', 'Unknown')
            name = device.get('name', 'Unknown Device')
            print(f"  {i:2d}. MAC: {mac:17} | Name: {name}")
    else:
        print("  No Bluetooth devices detected (may need bluetooth enabled or root)")
    
    print()
    input("Press Enter to continue to DNS enumeration...")
    print()
    
    print("🚀 PHASE 2: DNS INFRASTRUCTURE DISCOVERY")
    print("-" * 50)
    print("Performing DNS enumeration to find off-network devices...")
    print()
    
    dns_devices = discovery.dns_enumeration()
    
    if dns_devices:
        print(f"Found {len(dns_devices)} devices via DNS:")
        for i, device in enumerate(dns_devices, 1):
            ip = device.get('ip', 'Unknown')
            hostname = device.get('hostname', 'No hostname')
            print(f"  {i:2d}. IP: {ip:15} | Hostname: {hostname}")
    else:
        print("  No devices found via DNS enumeration")
    
    print()
    input("Press Enter to continue to passive discovery...")
    print()
    
    print("🚀 PHASE 3: PASSIVE OFF-NETWORK DISCOVERY")
    print("-" * 50)
    print("Analyzing ARP table and network connections...")
    print()
    
    # ARP Discovery
    arp_devices = discovery.arp_table_discovery()
    print(f"📋 ARP Table Analysis: Found {len(arp_devices)} devices")
    
    for device in arp_devices:
        ip = device.get('ip', 'Unknown')
        hostname = device.get('hostname', 'No hostname')
        mac = device.get('mac', 'Unknown')
        if hostname != ip:  # Show devices with interesting hostnames
            print(f"  Gateway/Remote: IP: {ip:15} | MAC: {mac:17} | Host: {hostname}")
    
    print()
    
    # Network Connections
    connections = discovery.netstat_connections()
    print(f"🔗 Network Connections: Found {len(connections)} active connections")
    
    remote_connections = [c for c in connections if c.get('ip') not in ['127.0.0.1', '0.0.0.0']]
    if remote_connections:
        print("  Remote connections (potential off-network devices):")
        for conn in remote_connections[:5]:  # Show first 5
            ip = conn.get('ip', 'Unknown')
            port = conn.get('port', '?')
            protocol = conn.get('protocol', 'TCP')
            state = conn.get('state', 'Unknown')
            print(f"    {protocol} {ip}:{port} ({state})")
    
    print()
    input("Press Enter to see comprehensive results...")
    print()
    
    print("🚀 COMPREHENSIVE OFF-NETWORK DISCOVERY RESULTS")
    print("=" * 70)
    
    # Compile all results
    all_devices = []
    
    # Add WiFi networks as devices
    for network in wifi_networks:
        all_devices.append({
            'type': 'WiFi Access Point',
            'identifier': network.get('bssid', 'Unknown'),
            'name': network.get('ssid', 'Hidden'),
            'details': f"Ch: {network.get('channel', '?')}, Signal: {network.get('signal', 'Unknown')}",
            'status': 'Not Connected',
            'discovery_method': 'WiFi Scan'
        })
    
    # Add Bluetooth devices
    for device in bt_devices:
        all_devices.append({
            'type': 'Bluetooth Device',
            'identifier': device.get('mac', 'Unknown'),
            'name': device.get('name', 'Unknown Device'),
            'details': 'Bluetooth proximity',
            'status': 'Not Paired',
            'discovery_method': 'Bluetooth Scan'
        })
    
    # Add DNS devices
    for device in dns_devices:
        all_devices.append({
            'type': 'Network Device',
            'identifier': device.get('ip', 'Unknown'),
            'name': device.get('hostname', 'No hostname'),
            'details': 'DNS enumeration',
            'status': 'Off-network',
            'discovery_method': 'DNS Lookup'
        })
    
    # Add remote connections
    for conn in remote_connections:
        all_devices.append({
            'type': 'Remote Connection',
            'identifier': conn.get('ip', 'Unknown'),
            'name': f"Port {conn.get('port', '?')}",
            'details': f"{conn.get('protocol', 'TCP')} {conn.get('state', 'Unknown')}",
            'status': 'Active Connection',
            'discovery_method': 'Connection Analysis'
        })
    
    print(f"SUMMARY: Discovered {len(all_devices)} off-network devices")
    print()
    
    if all_devices:
        print("DEVICE LISTING:")
        print("-" * 100)
        print(f"{'#':>3} {'Type':15} {'Identifier':18} {'Name/Service':20} {'Status':15} {'Method':15}")
        print("-" * 100)
        
        for i, device in enumerate(all_devices, 1):
            device_type = device['type'][:14]
            identifier = device['identifier'][:17]
            name = device['name'][:19]
            status = device['status'][:14]
            method = device['discovery_method'][:14]
            
            print(f"{i:3d} {device_type:15} {identifier:18} {name:20} {status:15} {method:15}")
        
        print("-" * 100)
        
        # Category summary
        categories = {}
        for device in all_devices:
            category = device['type']
            categories[category] = categories.get(category, 0) + 1
        
        print()
        print("DEVICE CATEGORIES:")
        for category, count in categories.items():
            print(f"  {category}: {count} devices")
    
    else:
        print("No off-network devices discovered.")
        print()
        print("TROUBLESHOOTING:")
        print("- Ensure wireless interface is available for WiFi scanning")
        print("- Enable Bluetooth for device discovery")
        print("- Run with root privileges for full capabilities")
        print("- Check that nmap and wireless tools are installed")
    
    print()
    print("=" * 70)
    print("OFF-NETWORK DISCOVERY DEMONSTRATION COMPLETE")
    print()
    print("🔍 WHAT WE DISCOVERED:")
    print("• WiFi networks in range (access points you're not connected to)")
    print("• Bluetooth devices in proximity (paired and unpaired)")
    print("• Devices found through DNS infrastructure")
    print("• Remote devices from active network connections")
    print()
    print("💡 KEY INSIGHTS:")
    print("• These devices are NOT on your current network")
    print("• WiFi/Bluetooth devices are in physical proximity")
    print("• DNS devices may be on different network segments")
    print("• Remote connections show active communication endpoints")
    print()
    print("⚠️  REMEMBER: Only scan networks/devices you own or have permission to test!")
    print("=" * 70)

if __name__ == "__main__":
    main()