#!/usr/bin/env python3
"""
Network Discovery Automation Tool
A comprehensive tool for discovering devices across multiple network segments
and using various detection techniques.

Author: Network Discovery Tool
Version: 1.0
"""

import subprocess
import socket
import json
import csv
import argparse
import threading
import time
import re
import sys
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
import ipaddress
try:
    import netifaces
    NETIFACES_AVAILABLE = True
except ImportError:
    NETIFACES_AVAILABLE = False

try:
    from vulnerability_analyzer import VulnerabilityAnalyzer
    VULN_ANALYZER_AVAILABLE = True
except ImportError:
    VULN_ANALYZER_AVAILABLE = False

class NetworkDiscovery:
    """Main class for network discovery operations"""
    
    def __init__(self, verbose: bool = False, output_format: str = "console"):
        self.verbose = verbose
        self.output_format = output_format
        self.discovered_devices = []
        self.scan_results = {
            "network_scan": [],
            "arp_discovery": [],
            "dns_enumeration": [],
            "wifi_discovery": [],
            "bluetooth_discovery": [],
            "passive_monitoring": []
        }
        self.start_time = datetime.now()
        
    def log(self, message: str, level: str = "INFO"):
        """Log messages with timestamp"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if self.verbose or level == "ERROR":
            print(f"[{timestamp}] {level}: {message}")
    
    def run_command(self, command: str, timeout: int = 30) -> tuple:
        """Execute shell command and return output"""
        try:
            self.log(f"Executing: {command}", "DEBUG")
            result = subprocess.run(
                command.split(),
                capture_output=True,
                text=True,
                timeout=timeout
            )
            return result.returncode, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            self.log(f"Command timed out: {command}", "ERROR")
            return -1, "", "Command timed out"
        except Exception as e:
            self.log(f"Command failed: {command} - {str(e)}", "ERROR")
            return -1, "", str(e)
    
    def get_network_interfaces(self) -> List[Dict]:
        """Get all network interfaces and their details"""
        interfaces = []
        
        if NETIFACES_AVAILABLE:
            try:
                for interface in netifaces.interfaces():
                    addrs = netifaces.ifaddresses(interface)
                    if netifaces.AF_INET in addrs:
                        for addr in addrs[netifaces.AF_INET]:
                            interfaces.append({
                                "interface": interface,
                                "ip": addr.get("addr"),
                                "netmask": addr.get("netmask"),
                                "broadcast": addr.get("broadcast")
                            })
            except Exception as e:
                self.log(f"Error getting interfaces with netifaces: {e}", "ERROR")
        else:
            # Fallback method using ip command
            try:
                returncode, stdout, stderr = self.run_command("ip addr show")
                if returncode == 0:
                    current_iface = None
                    for line in stdout.split('\n'):
                        line = line.strip()
                        # Parse interface name
                        if ': ' in line and 'state' in line.upper():
                            parts = line.split(': ')
                            if len(parts) >= 2:
                                current_iface = parts[1].split('@')[0]
                        # Parse IP addresses
                        elif line.startswith('inet ') and current_iface:
                            parts = line.split()
                            if len(parts) >= 2:
                                ip_cidr = parts[1]
                                if '/' in ip_cidr:
                                    ip, cidr = ip_cidr.split('/')
                                    try:
                                        network = ipaddress.IPv4Network(f"{ip}/{cidr}", strict=False)
                                        netmask = str(network.netmask)
                                        interfaces.append({
                                            "interface": current_iface,
                                            "ip": ip,
                                            "netmask": netmask,
                                            "broadcast": str(network.broadcast_address) if network.broadcast_address else ""
                                        })
                                    except Exception as e:
                                        self.log(f"Error parsing network {ip_cidr}: {e}", "DEBUG")
            except Exception as e:
                self.log(f"Error getting interfaces with fallback method: {e}", "ERROR")
        
        return interfaces
    
    def calculate_network_ranges(self) -> List[str]:
        """Calculate network ranges from interfaces"""
        ranges = []
        interfaces = self.get_network_interfaces()
        
        for iface in interfaces:
            if iface["ip"] and iface["netmask"]:
                try:
                    network = ipaddress.IPv4Network(
                        f"{iface['ip']}/{iface['netmask']}", 
                        strict=False
                    )
                    ranges.append(str(network))
                except Exception as e:
                    self.log(f"Error calculating range for {iface}: {e}", "ERROR")
        
        return ranges

class NetworkScanner(NetworkDiscovery):
    """Network scanning functions"""
    
    def nmap_discovery(self, target: str, scan_type: str = "ping") -> List[Dict]:
        """Perform nmap discovery scan"""
        self.log(f"Starting nmap {scan_type} scan on {target}")
        devices = []
        
        scan_options = {
            "ping": "-sn",
            "syn": "-sS",
            "comprehensive": "-sS -sV -O -A",
            "fast": "-F -T4"
        }
        
        nmap_cmd = f"nmap {scan_options.get(scan_type, '-sn')} {target}"
        returncode, stdout, stderr = self.run_command(nmap_cmd, timeout=300)
        
        if returncode == 0:
            # Parse nmap output
            lines = stdout.split('\n')
            current_device = {}
            
            for line in lines:
                line = line.strip()
                if "Nmap scan report for" in line:
                    if current_device:
                        devices.append(current_device)
                    # Extract IP and hostname
                    match = re.search(r'Nmap scan report for (.+)', line)
                    if match:
                        target_info = match.group(1)
                        if '(' in target_info and ')' in target_info:
                            hostname = target_info.split('(')[0].strip()
                            ip = target_info.split('(')[1].replace(')', '')
                        else:
                            hostname = ""
                            ip = target_info
                        
                        current_device = {
                            "ip": ip,
                            "hostname": hostname,
                            "status": "up",
                            "ports": [],
                            "os": "",
                            "mac": "",
                            "scan_type": scan_type,
                            "discovered_by": "nmap"
                        }
                
                elif "MAC Address:" in line:
                    match = re.search(r'MAC Address: ([0-9A-F:]{17})', line)
                    if match and current_device:
                        current_device["mac"] = match.group(1)
                
                elif "Host is up" in line:
                    if current_device:
                        current_device["status"] = "up"
                
                elif "open" in line and "/" in line:
                    if current_device:
                        current_device["ports"].append(line.strip())
            
            if current_device:
                devices.append(current_device)
        else:
            self.log(f"Nmap scan failed: {stderr}", "ERROR")
        
        self.log(f"Nmap scan completed. Found {len(devices)} devices")
        return devices
    
    def masscan_discovery(self, target: str, ports: str = "1-1000") -> List[Dict]:
        """Perform masscan port discovery"""
        self.log(f"Starting masscan on {target} ports {ports}")
        devices = []
        
        masscan_cmd = f"masscan {target} -p{ports} --rate=1000"
        returncode, stdout, stderr = self.run_command(masscan_cmd, timeout=180)
        
        if returncode == 0:
            lines = stdout.split('\n')
            device_dict = {}
            
            for line in lines:
                if "open" in line:
                    # Parse masscan output: "open tcp 80 192.168.1.1"
                    parts = line.split()
                    if len(parts) >= 4:
                        port = parts[2]
                        ip = parts[3]
                        
                        if ip not in device_dict:
                            device_dict[ip] = {
                                "ip": ip,
                                "ports": [],
                                "discovered_by": "masscan",
                                "status": "up"
                            }
                        device_dict[ip]["ports"].append(f"{port}/tcp")
            
            devices = list(device_dict.values())
        else:
            self.log(f"Masscan failed: {stderr}", "ERROR")
        
        self.log(f"Masscan completed. Found {len(devices)} devices")
        return devices
    
    def subnet_discovery(self) -> List[Dict]:
        """Discover devices on local subnets"""
        self.log("Starting subnet discovery")
        all_devices = []
        
        network_ranges = self.calculate_network_ranges()
        
        for network_range in network_ranges:
            self.log(f"Scanning network range: {network_range}")
            devices = self.nmap_discovery(network_range)
            all_devices.extend(devices)
        
        return all_devices

class PassiveDiscovery(NetworkDiscovery):
    """Passive network monitoring and discovery"""
    
    def arp_table_discovery(self) -> List[Dict]:
        """Discover devices from ARP table"""
        self.log("Starting ARP table discovery")
        devices = []
        
        # Get ARP table
        returncode, stdout, stderr = self.run_command("arp -a")
        
        if returncode == 0:
            lines = stdout.split('\n')
            for line in lines:
                # Parse ARP entries: "hostname (192.168.1.1) at aa:bb:cc:dd:ee:ff [ether] on eth0"
                match = re.search(r'(\S+)\s+\((\d+\.\d+\.\d+\.\d+)\)\s+at\s+([0-9a-f:]{17})', line, re.I)
                if match:
                    hostname, ip, mac = match.groups()
                    devices.append({
                        "hostname": hostname if hostname != "?" else "",
                        "ip": ip,
                        "mac": mac.upper(),
                        "discovered_by": "arp_table",
                        "status": "up"
                    })
        else:
            self.log(f"ARP table read failed: {stderr}", "ERROR")
        
        self.log(f"ARP discovery completed. Found {len(devices)} devices")
        return devices
    
    def dns_enumeration(self, domain: str = "") -> List[Dict]:
        """Perform DNS enumeration"""
        self.log("Starting DNS enumeration")
        devices = []
        
        # Get DNS servers
        try:
            with open('/etc/resolv.conf', 'r') as f:
                dns_servers = []
                for line in f:
                    if line.startswith('nameserver'):
                        dns_servers.append(line.split()[1])
        except Exception as e:
            self.log(f"Error reading DNS config: {e}", "ERROR")
            return devices
        
        # Try reverse DNS on local ranges
        network_ranges = self.calculate_network_ranges()
        
        for network_range in network_ranges:
            try:
                network = ipaddress.IPv4Network(network_range)
                # Sample some IPs for reverse DNS
                sample_ips = list(network.hosts())[:50]  # Limit to first 50
                
                for ip in sample_ips:
                    try:
                        hostname = socket.gethostbyaddr(str(ip))[0]
                        devices.append({
                            "ip": str(ip),
                            "hostname": hostname,
                            "discovered_by": "dns_reverse",
                            "status": "unknown"
                        })
                    except socket.herror:
                        pass  # No reverse DNS entry
                    except Exception as e:
                        if self.verbose:
                            self.log(f"DNS error for {ip}: {e}", "DEBUG")
            except Exception as e:
                self.log(f"Error in DNS enumeration for {network_range}: {e}", "ERROR")
        
        self.log(f"DNS enumeration completed. Found {len(devices)} devices")
        return devices
    
    def netstat_connections(self) -> List[Dict]:
        """Analyze network connections"""
        self.log("Analyzing network connections")
        connections = []
        
        returncode, stdout, stderr = self.run_command("netstat -tuln")
        
        if returncode == 0:
            lines = stdout.split('\n')
            for line in lines:
                if 'LISTEN' in line or 'ESTABLISHED' in line:
                    parts = line.split()
                    if len(parts) >= 4:
                        local_addr = parts[3]
                        if ':' in local_addr:
                            ip, port = local_addr.rsplit(':', 1)
                            if ip not in ['0.0.0.0', '127.0.0.1', '::1', '*']:
                                connections.append({
                                    "ip": ip,
                                    "port": port,
                                    "state": "LISTEN" if "LISTEN" in line else "ESTABLISHED",
                                    "discovered_by": "netstat",
                                    "protocol": "TCP" if "tcp" in line else "UDP"
                                })
        
        self.log(f"Network connection analysis completed. Found {len(connections)} connections")
        return connections

class OffNetworkDiscovery(NetworkDiscovery):
    """Off-network device discovery methods"""
    
    def nearby_device_scan(self) -> List[Dict]:
        """Scan for devices in physical proximity using multiple methods"""
        self.log("Starting nearby device scan (off-network)")
        devices = []
        
        # Combine wireless methods
        wifi_devices = self.wifi_discovery()
        bt_devices = self.bluetooth_discovery()
        
        # Convert WiFi networks to device format
        for network in wifi_devices:
            devices.append({
                "bssid": network.get("bssid"),
                "ssid": network.get("ssid", "Hidden"),
                "type": "wifi_access_point",
                "channel": network.get("channel"),
                "signal": network.get("signal"),
                "encryption": network.get("encryption"),
                "discovered_by": "nearby_wifi_scan",
                "connection_status": "not_connected"
            })
        
        devices.extend(bt_devices)
        
        self.log(f"Nearby device scan completed. Found {len(devices)} devices")
        return devices
    
    def cross_network_enumeration(self) -> List[Dict]:
        """Enumerate devices across different network segments"""
        self.log("Starting cross-network enumeration")
        devices = []
        
        # Common network ranges that might be accessible
        common_ranges = [
            "172.16.1.0/24",   # Common corporate
            "192.168.0.0/24",  # Common home router default
            "192.168.100.0/24", # Common guest network
            "10.0.1.0/24",     # Common corporate
        ]
        
        for network_range in common_ranges:
            self.log(f"Trying cross-network scan: {network_range}")
            try:
                # Quick ping sweep only
                nmap_cmd = f"nmap -sn --max-retries 1 -T4 {network_range}"
                returncode, stdout, stderr = self.run_command(nmap_cmd, timeout=60)
                
                if returncode == 0 and "Nmap scan report for" in stdout:
                    lines = stdout.split('\n')
                    for line in lines:
                        if "Nmap scan report for" in line:
                            match = re.search(r'Nmap scan report for (.+)', line)
                            if match:
                                target_info = match.group(1)
                                if '(' in target_info and ')' in target_info:
                                    hostname = target_info.split('(')[0].strip()
                                    ip = target_info.split('(')[1].replace(')', '')
                                else:
                                    hostname = ""
                                    ip = target_info
                                
                                devices.append({
                                    "ip": ip,
                                    "hostname": hostname,
                                    "network_range": network_range,
                                    "discovered_by": "cross_network_scan",
                                    "status": "up",
                                    "connection_status": "different_network"
                                })
            except Exception as e:
                self.log(f"Cross-network scan failed for {network_range}: {e}", "DEBUG")
        
        self.log(f"Cross-network enumeration completed. Found {len(devices)} devices")
        return devices

class WirelessDiscovery(NetworkDiscovery):
    """Wireless device discovery (WiFi and Bluetooth)"""
    
    def wifi_discovery(self) -> List[Dict]:
        """Discover WiFi networks and devices"""
        self.log("Starting WiFi discovery")
        networks = []
        
        # Try iwlist scan
        returncode, stdout, stderr = self.run_command("iwlist scan", timeout=60)
        
        if returncode == 0:
            current_network = {}
            lines = stdout.split('\n')
            
            for line in lines:
                line = line.strip()
                
                if "Cell" in line and "Address:" in line:
                    if current_network:
                        networks.append(current_network)
                    
                    # Extract BSSID
                    match = re.search(r'Address: ([0-9A-F:]{17})', line, re.I)
                    if match:
                        current_network = {
                            "bssid": match.group(1),
                            "ssid": "",
                            "channel": "",
                            "signal": "",
                            "encryption": "",
                            "discovered_by": "wifi_scan",
                            "type": "wifi_ap"
                        }
                
                elif "ESSID:" in line:
                    match = re.search(r'ESSID:"([^"]*)"', line)
                    if match and current_network:
                        current_network["ssid"] = match.group(1)
                
                elif "Channel:" in line:
                    match = re.search(r'Channel:(\d+)', line)
                    if match and current_network:
                        current_network["channel"] = match.group(1)
                
                elif "Quality=" in line:
                    match = re.search(r'Signal level=(-?\d+)', line)
                    if match and current_network:
                        current_network["signal"] = match.group(1) + " dBm"
                
                elif "Encryption key:" in line:
                    if "on" in line and current_network:
                        current_network["encryption"] = "WEP/WPA"
            
            if current_network:
                networks.append(current_network)
        else:
            self.log(f"WiFi scan failed: {stderr}", "ERROR")
        
        self.log(f"WiFi discovery completed. Found {len(networks)} networks")
        return networks
    
    def bluetooth_discovery(self) -> List[Dict]:
        """Discover Bluetooth devices"""
        self.log("Starting Bluetooth discovery")
        devices = []
        
        # Try hcitool scan
        returncode, stdout, stderr = self.run_command("hcitool scan", timeout=30)
        
        if returncode == 0:
            lines = stdout.split('\n')
            for line in lines:
                line = line.strip()
                if ':' in line and len(line.split()) >= 2:
                    parts = line.split(None, 1)
                    if len(parts) == 2:
                        mac_addr, device_name = parts
                        if re.match(r'^[0-9A-F:]{17}$', mac_addr, re.I):
                            devices.append({
                                "mac": mac_addr,
                                "name": device_name,
                                "discovered_by": "bluetooth_scan",
                                "type": "bluetooth_device"
                            })
        else:
            self.log("Bluetooth scan failed - may need to enable bluetooth", "ERROR")
        
        self.log(f"Bluetooth discovery completed. Found {len(devices)} devices")
        return devices

class NetworkDiscoveryTool(NetworkScanner, PassiveDiscovery, OffNetworkDiscovery, WirelessDiscovery):
    """Main discovery tool combining all methods"""
    
    def comprehensive_scan(self, target_networks: List[str] = None, 
                          enable_wireless: bool = True,
                          enable_passive: bool = True,
                          scan_type: str = "ping") -> Dict:
        """Run comprehensive network discovery"""
        self.log("Starting comprehensive network discovery")
        
        # Initialize results
        all_results = {
            "scan_info": {
                "start_time": self.start_time.isoformat(),
                "scan_type": scan_type,
                "target_networks": target_networks or "auto-detected"
            },
            "devices": [],
            "networks": [],
            "summary": {}
        }
        
        # Network scanning
        if not target_networks:
            target_networks = self.calculate_network_ranges()
        
        for network in target_networks:
            self.log(f"Scanning network: {network}")
            devices = self.nmap_discovery(network, scan_type)
            all_results["devices"].extend(devices)
        
        # Passive discovery
        if enable_passive:
            arp_devices = self.arp_table_discovery()
            all_results["devices"].extend(arp_devices)
            
            dns_devices = self.dns_enumeration()
            all_results["devices"].extend(dns_devices)
            
            connections = self.netstat_connections()
            all_results["devices"].extend(connections)
        
        # Wireless discovery
        if enable_wireless:
            wifi_networks = self.wifi_discovery()
            all_results["networks"].extend(wifi_networks)
            
            bt_devices = self.bluetooth_discovery()
            all_results["devices"].extend(bt_devices)
        
        # Remove duplicates and create summary
        unique_devices = self.deduplicate_devices(all_results["devices"])
        all_results["devices"] = unique_devices
        all_results["summary"] = self.generate_summary(all_results)
        
        self.log(f"Discovery completed. Found {len(unique_devices)} unique devices")
        return all_results
    
    def deduplicate_devices(self, devices: List[Dict]) -> List[Dict]:
        """Remove duplicate devices based on IP/MAC"""
        seen = set()
        unique_devices = []
        
        for device in devices:
            # Create a unique key based on available identifiers
            key_parts = []
            if device.get("ip"):
                key_parts.append(("ip", device["ip"]))
            if device.get("mac"):
                key_parts.append(("mac", device["mac"]))
            if device.get("bssid"):
                key_parts.append(("bssid", device["bssid"]))
            
            if not key_parts:
                # No unique identifiers, add anyway
                unique_devices.append(device)
                continue
            
            key = tuple(sorted(key_parts))
            if key not in seen:
                seen.add(key)
                unique_devices.append(device)
            else:
                # Merge information if we've seen this device
                for existing in unique_devices:
                    existing_key_parts = []
                    if existing.get("ip"):
                        existing_key_parts.append(("ip", existing["ip"]))
                    if existing.get("mac"):
                        existing_key_parts.append(("mac", existing["mac"]))
                    if existing.get("bssid"):
                        existing_key_parts.append(("bssid", existing["bssid"]))
                    
                    existing_key = tuple(sorted(existing_key_parts))
                    if existing_key == key:
                        # Merge data
                        for field in ["hostname", "ports", "os", "signal"]:
                            if not existing.get(field) and device.get(field):
                                existing[field] = device[field]
                        break
        
        return unique_devices
    
    def generate_summary(self, results: Dict) -> Dict:
        """Generate discovery summary"""
        devices = results.get("devices", [])
        networks = results.get("networks", [])
        
        summary = {
            "total_devices": len(devices),
            "total_networks": len(networks),
            "device_types": {},
            "discovery_methods": {},
            "status_count": {}
        }
        
        for device in devices:
            # Count by discovery method
            method = device.get("discovered_by", "unknown")
            summary["discovery_methods"][method] = summary["discovery_methods"].get(method, 0) + 1
            
            # Count by status
            status = device.get("status", "unknown")
            summary["status_count"][status] = summary["status_count"].get(status, 0) + 1
            
            # Count by type
            device_type = device.get("type", "network_device")
            summary["device_types"][device_type] = summary["device_types"].get(device_type, 0) + 1
        
        return summary
    
    def export_results(self, results: Dict, filename: str = None):
        """Export results to various formats"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"network_discovery_{timestamp}"
        
        # JSON export
        json_file = f"{filename}.json"
        with open(json_file, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        self.log(f"Results exported to {json_file}")
        
        # CSV export for devices
        csv_file = f"{filename}_devices.csv"
        if results.get("devices"):
            devices = results["devices"]
            if devices:
                fieldnames = set()
                for device in devices:
                    fieldnames.update(device.keys())
                fieldnames = sorted(list(fieldnames))
                
                with open(csv_file, 'w', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(devices)
                self.log(f"Device data exported to {csv_file}")
        
        return json_file, csv_file
    
    def analyze_vulnerabilities(self, results: Dict) -> Optional[Dict]:
        """Analyze discovered devices for vulnerabilities and exploits"""
        if not VULN_ANALYZER_AVAILABLE:
            self.log("Vulnerability analyzer not available. Install vulnerability_analyzer.py", "ERROR")
            return None
        
        self.log("Starting vulnerability analysis of discovered devices")
        
        try:
            analyzer = VulnerabilityAnalyzer(verbose=self.verbose)
            devices = results.get("devices", [])
            
            if not devices:
                self.log("No devices found for vulnerability analysis", "ERROR")
                return None
            
            # Analyze each device
            vulnerability_results = {
                "analysis_info": {
                    "timestamp": datetime.now().isoformat(),
                    "devices_analyzed": len(devices),
                    "analyzer_version": "1.0"
                },
                "device_analyses": [],
                "risk_summary": {"critical": 0, "high": 0, "medium": 0, "low": 0},
                "exploit_suggestions": [],
                "security_report": ""
            }
            
            for device in devices:
                analysis = analyzer.analyze_device(device)
                vulnerability_results["device_analyses"].append(analysis)
                
                # Update risk summary
                risk_level = analysis["risk_level"]
                vulnerability_results["risk_summary"][risk_level] += 1
                
                # Generate exploit suggestions for high-risk devices
                if risk_level in ["high", "critical"]:
                    suggestions = analyzer.generate_exploit_suggestions(analysis)
                    vulnerability_results["exploit_suggestions"].append({
                        "device": f"{device.get('ip')} ({device.get('hostname', 'Unknown')})",
                        "risk_level": risk_level,
                        "suggestions": suggestions
                    })
            
            # Generate comprehensive security report
            vulnerability_results["security_report"] = analyzer.generate_security_report(devices)
            
            self.log(f"Vulnerability analysis completed. Found {len(vulnerability_results['device_analyses'])} analyzed devices")
            return vulnerability_results
            
        except Exception as e:
            self.log(f"Vulnerability analysis failed: {e}", "ERROR")
            return None
    
    def print_vulnerability_summary(self, vuln_results: Dict):
        """Print a summary of vulnerability analysis results"""
        if not vuln_results:
            return
        
        print("\n" + "="*70)
        print("VULNERABILITY ANALYSIS SUMMARY")
        print("="*70)
        
        # Risk summary
        risk_summary = vuln_results["risk_summary"]
        total_devices = sum(risk_summary.values())
        
        print(f"\n📊 RISK DISTRIBUTION ({total_devices} devices analyzed):")
        for risk_level, count in risk_summary.items():
            if count > 0:
                emoji = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}[risk_level]
                print(f"  {emoji} {risk_level.upper()}: {count} devices")
        
        # High-risk device alerts
        high_risk_devices = []
        for analysis in vuln_results["device_analyses"]:
            if analysis["risk_level"] in ["critical", "high"]:
                device_info = analysis["device_info"]
                high_risk_devices.append(f"{device_info['ip']} ({device_info.get('hostname', 'Unknown')})")
        
        if high_risk_devices:
            print(f"\n⚠️  HIGH-RISK DEVICES REQUIRING IMMEDIATE ATTENTION:")
            for device in high_risk_devices:
                print(f"  • {device}")
        
        # Top vulnerabilities
        all_vulns = {}
        for analysis in vuln_results["device_analyses"]:
            for vuln in analysis["vulnerabilities"]:
                vuln_key = f"{vuln.get('service', vuln.get('port', 'Unknown'))}"
                all_vulns[vuln_key] = all_vulns.get(vuln_key, 0) + 1
        
        if all_vulns:
            print(f"\n🎯 TOP VULNERABILITY TYPES:")
            sorted_vulns = sorted(all_vulns.items(), key=lambda x: x[1], reverse=True)
            for vuln_type, count in sorted_vulns[:5]:
                print(f"  • {vuln_type}: {count} devices")
        
        # Exploit suggestions for high-risk devices
        if vuln_results["exploit_suggestions"]:
            print(f"\n🔥 EXPLOIT OPPORTUNITIES DETECTED:")
            for suggestion in vuln_results["exploit_suggestions"][:3]:  # Show top 3
                device = suggestion["device"]
                risk = suggestion["risk_level"]
                enum_cmds = len(suggestion["suggestions"].get("enumeration_commands", []))
                exploit_cmds = len(suggestion["suggestions"].get("exploit_commands", []))
                print(f"  • {device} [{risk.upper()}] - {enum_cmds} enumeration, {exploit_cmds} exploit commands")
        
        print(f"\n💡 QUICK ACTIONS:")
        print(f"  • Run full vulnerability report: see detailed analysis below")
        print(f"  • Focus on critical/high-risk devices first")
        print(f"  • Use suggested tools for deeper enumeration")
        print(f"  • Consider network segmentation for high-risk devices")
        
        print("\n" + "="*70)
    
    def print_results(self, results: Dict):
        """Print results to console"""
        print("\n" + "="*60)
        print("NETWORK DISCOVERY RESULTS")
        print("="*60)
        
        # Print summary
        summary = results.get("summary", {})
        print(f"\nSUMMARY:")
        print(f"  Total Devices Found: {summary.get('total_devices', 0)}")
        print(f"  Total Networks Found: {summary.get('total_networks', 0)}")
        
        # Discovery methods
        if summary.get("discovery_methods"):
            print(f"\n  Discovery Methods:")
            for method, count in summary["discovery_methods"].items():
                print(f"    {method}: {count}")
        
        # Device status
        if summary.get("status_count"):
            print(f"\n  Device Status:")
            for status, count in summary["status_count"].items():
                print(f"    {status}: {count}")
        
        # Print devices
        devices = results.get("devices", [])
        if devices:
            print(f"\nDEVICES FOUND:")
            print("-" * 80)
            for i, device in enumerate(devices, 1):
                print(f"{i:3d}. IP: {device.get('ip', 'N/A'):15} "
                      f"MAC: {device.get('mac', 'N/A'):17} "
                      f"Hostname: {device.get('hostname', 'N/A'):20} "
                      f"Method: {device.get('discovered_by', 'N/A')}")
                
                if device.get('ports'):
                    ports = device['ports']
                    if isinstance(ports, list):
                        ports_str = ', '.join(ports[:5])  # Show first 5 ports
                        if len(ports) > 5:
                            ports_str += f" (+{len(ports)-5} more)"
                    else:
                        ports_str = str(ports)
                    print(f"     Ports: {ports_str}")
        
        # Print networks (WiFi)
        networks = results.get("networks", [])
        if networks:
            print(f"\nWIRELESS NETWORKS FOUND:")
            print("-" * 80)
            for i, network in enumerate(networks, 1):
                print(f"{i:3d}. SSID: {network.get('ssid', 'Hidden'):20} "
                      f"BSSID: {network.get('bssid', 'N/A'):17} "
                      f"Channel: {network.get('channel', 'N/A'):2} "
                      f"Signal: {network.get('signal', 'N/A')}")
        
        print("\n" + "="*60)

def main():
    """Main function with CLI interface"""
    parser = argparse.ArgumentParser(
        description="Comprehensive Network Discovery Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 network_discovery.py                          # Basic scan
  python3 network_discovery.py -v -t comprehensive     # Verbose comprehensive scan
  python3 network_discovery.py -n 192.168.1.0/24      # Scan specific network
  python3 network_discovery.py --no-wireless           # Skip wireless discovery
  python3 network_discovery.py -o results              # Export results
        """
    )
    
    parser.add_argument('-v', '--verbose', action='store_true',
                       help='Enable verbose output')
    parser.add_argument('-t', '--scan-type', choices=['ping', 'syn', 'comprehensive', 'fast'],
                       default='ping', help='Type of network scan to perform')
    parser.add_argument('-n', '--network', action='append',
                       help='Network range to scan (can be used multiple times)')
    parser.add_argument('--no-passive', action='store_true',
                       help='Disable passive discovery methods')
    parser.add_argument('--no-wireless', action='store_true',
                       help='Disable wireless discovery')
    parser.add_argument('-o', '--output', help='Output filename prefix for exports')
    parser.add_argument('--format', choices=['console', 'json', 'csv', 'all'],
                       default='console', help='Output format')
    
    args = parser.parse_args()
    
    # Check if running as root for some operations
    if os.geteuid() != 0:
        print("Warning: Some discovery methods require root privileges for full functionality")
        print("Consider running with sudo for complete results\n")
    
    # Initialize discovery tool
    discovery = NetworkDiscoveryTool(
        verbose=args.verbose,
        output_format=args.format
    )
    
    try:
        # Run comprehensive scan
        results = discovery.comprehensive_scan(
            target_networks=args.network,
            enable_wireless=not args.no_wireless,
            enable_passive=not args.no_passive,
            scan_type=args.scan_type
        )
        
        # Output results
        if args.format in ['console', 'all']:
            discovery.print_results(results)
        
        if args.format in ['json', 'csv', 'all'] or args.output:
            json_file, csv_file = discovery.export_results(results, args.output)
            print(f"\nResults exported to: {json_file}, {csv_file}")
    
    except KeyboardInterrupt:
        print("\nScan interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"Error during discovery: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()