#!/usr/bin/env python3
"""
Interactive Network Discovery Tool
A menu-driven interface for comprehensive network discovery
"""

import os
import sys
import subprocess
import json
from datetime import datetime
from typing import List, Dict

# ANSI Color Codes for Green Terminal Theme
class Colors:
    # Green color scheme
    BRIGHT_GREEN = '\033[92m'      # Bright green
    GREEN = '\033[32m'             # Standard green
    DARK_GREEN = '\033[32m'        # Dark green
    LIME = '\033[38;5;154m'        # Lime green
    MATRIX_GREEN = '\033[38;5;46m' # Matrix-style green
    
    # Other colors for accents
    WHITE = '\033[97m'             # Bright white
    GRAY = '\033[90m'              # Gray
    YELLOW = '\033[93m'            # Yellow for warnings
    RED = '\033[91m'               # Red for alerts
    CYAN = '\033[96m'              # Cyan for info
    
    # Formatting
    BOLD = '\033[1m'               # Bold text
    DIM = '\033[2m'                # Dim text
    RESET = '\033[0m'              # Reset colors
    
    # Background (keeping black)
    BG_BLACK = '\033[40m'          # Black background

# Import the main discovery tool
try:
    from network_discovery import NetworkDiscoveryTool
except ImportError:
    print("Error: network_discovery.py not found in the current directory")
    print("Make sure both files are in the same directory.")
    sys.exit(1)

class InteractiveNetworkDiscovery:
    def __init__(self):
        self.discovery_tool = None
        self.last_results = None
        self.scan_history = []
        
    def clear_screen(self):
        """Clear the terminal screen"""
        os.system('clear' if os.name == 'posix' else 'cls')
    
    def print_banner(self):
        """Print the application banner with 16-bit angel and enhanced green styling"""
        # 16-bit ASCII art angel (enhanced with more colors and detail)
        LIGHT_YELLOW = '\033[38;5;226m'
        GOLD = '\033[38;5;220m'
        SILVER = '\033[38;5;250m'
        PINK = '\033[38;5;213m'
        LIGHT_BLUE = '\033[38;5;87m'
        
        angel_art = f"""{Colors.MATRIX_GREEN}
    ████████████████████████████████████████████████████████████████████████████
    ██                          {Colors.BRIGHT_GREEN}👼 BRIGHT EYES 👼{Colors.MATRIX_GREEN}                          ██
    ██                               {GOLD}✨{LIGHT_YELLOW}✨{GOLD}✨{Colors.MATRIX_GREEN}                               ██
    ██                          {GOLD}✨{Colors.WHITE}████████{GOLD}✨{Colors.MATRIX_GREEN}                          ██
    ██                      {GOLD}✨{Colors.WHITE}████{LIGHT_YELLOW}██{Colors.WHITE}████{GOLD}✨{Colors.MATRIX_GREEN}                      ██
    ██                   {GOLD}✨{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{GOLD}✨{Colors.MATRIX_GREEN}                   ██
    ██                 {GOLD}✨{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}████{LIGHT_YELLOW}████{Colors.WHITE}████{LIGHT_YELLOW}██{Colors.WHITE}██{GOLD}✨{Colors.MATRIX_GREEN}                 ██
    ██               {GOLD}✨{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{GOLD}✨{Colors.MATRIX_GREEN}               ██
    ██             {Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}████{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}████{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.MATRIX_GREEN}             ██
    ██            {Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}████{LIGHT_YELLOW}████{Colors.WHITE}████{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{Colors.MATRIX_GREEN}            ██
    ██           {Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}████{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}████{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.MATRIX_GREEN}           ██
    ██          {Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{Colors.CYAN}██{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}████{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.CYAN}██{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{Colors.MATRIX_GREEN}          ██
    ██          {Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}████{Colors.CYAN}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.CYAN}████{Colors.WHITE}████{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.MATRIX_GREEN}          ██
    ██           {Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.CYAN}██{Colors.WHITE}██{Colors.CYAN}██{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.CYAN}██{Colors.WHITE}██{Colors.CYAN}██{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.MATRIX_GREEN}           ██
    ██            {Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.CYAN}████{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{Colors.CYAN}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.MATRIX_GREEN}            ██
    ██             {Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.CYAN}██{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}████{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.CYAN}██{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.MATRIX_GREEN}             ██
    ██              {Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{Colors.MATRIX_GREEN}              ██
    ██               {Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██████{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.MATRIX_GREEN}               ██
    ██                {Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}████████████{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.MATRIX_GREEN}                ██
    ██                 {Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}████{PINK}██{Colors.WHITE}████{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.MATRIX_GREEN}                 ██
    ██                  {Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{PINK}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.MATRIX_GREEN}                  ██
    ██                   {Colors.WHITE}██{LIGHT_YELLOW}██{PINK}██{Colors.WHITE}██{PINK}██{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.MATRIX_GREEN}                   ██
    ██                    {Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}████{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.MATRIX_GREEN}                    ██
    ██                     {Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{Colors.MATRIX_GREEN}                     ██
    ██                   {Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.MATRIX_GREEN}                   ██
    ██                 {Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}████{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.MATRIX_GREEN}                 ██
    ██               {Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.MATRIX_GREEN}               ██
    ██             {Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}████{LIGHT_YELLOW}████{Colors.WHITE}████{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.MATRIX_GREEN}             ██
    ██           {Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}████{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.MATRIX_GREEN}           ██
    ██         {Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}████{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}████{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.MATRIX_GREEN}         ██
    ██       {Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}████{LIGHT_YELLOW}████{Colors.WHITE}████{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.MATRIX_GREEN}       ██
    ██     {Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}████{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}████{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.MATRIX_GREEN}     ██
    ██   {Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}████{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}████{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.MATRIX_GREEN}   ██
    ██ {Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}████{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}████{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}████{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{Colors.MATRIX_GREEN} ██
    ██{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}████{LIGHT_YELLOW}████{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}████{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}████{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}██{Colors.WHITE}██{LIGHT_YELLOW}████{Colors.WHITE}██{Colors.MATRIX_GREEN}██
    ████████████████████████████████████████████████████████████████████████████{Colors.RESET}
        """
        
        # Main banner with green styling
        banner = f"""{angel_art}
{Colors.BRIGHT_GREEN}╔══════════════════════════════════════════════════════════════════════╗
║{Colors.MATRIX_GREEN}              Advanced Network Discovery & Vulnerability Analysis     {Colors.BRIGHT_GREEN}║
╠══════════════════════════════════════════════════════════════════════╣
║{Colors.GREEN}  🌐 Network Discovery     📡 Off-Network Detection                   {Colors.BRIGHT_GREEN}║
║{Colors.GREEN}  🔥 Vulnerability Analysis 🎯 Exploit Suggestions                    {Colors.BRIGHT_GREEN}║
║{Colors.GREEN}  📊 Risk Assessment       🛠️  Kali Tools Integration               {Colors.BRIGHT_GREEN}║
╚══════════════════════════════════════════════════════════════════════╝{Colors.RESET}
        """
        print(banner)
    
    def print_main_menu(self):
        """Display the main menu options with green styling"""
        menu = f"""
{Colors.BRIGHT_GREEN}┌───────────────────{Colors.MATRIX_GREEN} MAIN MENU {Colors.BRIGHT_GREEN}───────────────────┐
│{Colors.GREEN}                                                 {Colors.BRIGHT_GREEN}│
│{Colors.GREEN}  1. {Colors.LIME}Quick Local Network Scan                   {Colors.BRIGHT_GREEN}│
│{Colors.GREEN}  2. {Colors.LIME}Advanced Network Scanning                  {Colors.BRIGHT_GREEN}│
│{Colors.GREEN}  3. {Colors.LIME}Passive Discovery Only                     {Colors.BRIGHT_GREEN}│
│{Colors.GREEN}  4. {Colors.LIME}Wireless Discovery                         {Colors.BRIGHT_GREEN}│
│{Colors.GREEN}  5. {Colors.LIME}Off-Network Device Discovery {Colors.YELLOW}⭐{Colors.GREEN}            {Colors.BRIGHT_GREEN}│
│{Colors.GREEN}  6. {Colors.LIME}Custom Network Range Scan                  {Colors.BRIGHT_GREEN}│
│{Colors.GREEN}  7. {Colors.LIME}Comprehensive All-Methods Scan             {Colors.BRIGHT_GREEN}│
│{Colors.GREEN}  8. {Colors.LIME}Vulnerability Analysis {Colors.RED}🔥{Colors.GREEN}                  {Colors.BRIGHT_GREEN}│
│{Colors.GREEN}  9. {Colors.LIME}View Last Scan Results                     {Colors.BRIGHT_GREEN}│
│{Colors.GREEN}  10. {Colors.LIME}Export Results                            {Colors.BRIGHT_GREEN}│
│{Colors.GREEN}  11. {Colors.LIME}Scan History                              {Colors.BRIGHT_GREEN}│
│{Colors.GREEN}  12. {Colors.LIME}Tool Configuration                        {Colors.BRIGHT_GREEN}│
│{Colors.GREEN}  13. {Colors.LIME}Help & Documentation                      {Colors.BRIGHT_GREEN}│
│{Colors.GREEN}  0. {Colors.RED}Exit                                       {Colors.BRIGHT_GREEN}│
│{Colors.GREEN}                                                 {Colors.BRIGHT_GREEN}│
└─────────────────────────────────────────────────┘{Colors.RESET}
        """
        print(menu)
    
    def get_user_choice(self, prompt="Enter your choice: ", valid_choices=None):
        """Get and validate user input with green styling"""
        while True:
            try:
                # Add green styling to prompt if not already styled
                styled_prompt = prompt if '\033[' in prompt else f"{Colors.MATRIX_GREEN}{prompt}{Colors.RESET}"
                choice = input(f"\n{styled_prompt}").strip()
                if valid_choices and choice not in valid_choices:
                    print(f"{Colors.RED}Invalid choice. Please select from: {Colors.YELLOW}{', '.join(valid_choices)}{Colors.RESET}")
                    continue
                return choice
            except KeyboardInterrupt:
                print(f"\n\n{Colors.RED}Exiting...{Colors.RESET}")
                sys.exit(0)
            except EOFError:
                print(f"\n\n{Colors.RED}Exiting...{Colors.RESET}")
                sys.exit(0)
    
    def pause(self):
        """Pause execution and wait for user input"""
        input("\nPress Enter to continue...")
    
    def run_scan(self, scan_config):
        """Execute a scan with the given configuration"""
        print("\n" + "="*60)
        print("STARTING NETWORK DISCOVERY SCAN")
        print("="*60)
        
        # Show scan configuration
        print("\nScan Configuration:")
        for key, value in scan_config.items():
            print(f"  {key}: {value}")
        print("\n" + "-"*60)
        
        try:
            # Initialize discovery tool
            self.discovery_tool = NetworkDiscoveryTool(
                verbose=scan_config.get('verbose', True),
                output_format='console'
            )
            
            # Run the scan
            results = self.discovery_tool.comprehensive_scan(
                target_networks=scan_config.get('networks'),
                enable_wireless=scan_config.get('enable_wireless', True),
                enable_passive=scan_config.get('enable_passive', True),
                scan_type=scan_config.get('scan_type', 'ping')
            )
            
            # Store results
            self.last_results = results
            self.scan_history.append({
                'timestamp': datetime.now().isoformat(),
                'config': scan_config,
                'device_count': results['summary']['total_devices'],
                'network_count': results['summary']['total_networks']
            })
            
            # Display results
            self.discovery_tool.print_results(results)
            
            print("\n" + "="*60)
            print("SCAN COMPLETED SUCCESSFULLY")
            print("="*60)
            
        except Exception as e:
            print(f"\nError during scan: {e}")
            print("Check that you have the required tools installed (nmap, etc.)")
    
    def quick_local_scan(self):
        """Menu option 1: Quick local network scan"""
        self.clear_screen()
        self.print_banner()
        print(f"\n{Colors.BRIGHT_GREEN}🔍 QUICK LOCAL NETWORK SCAN{Colors.RESET}")
        print(f"{Colors.GREEN}{'='*50}{Colors.RESET}")
        print("This will scan your local network using auto-detected network ranges.")
        print("Wireless discovery will be disabled for faster scanning.")
        
        proceed = self.get_user_choice(f"{Colors.GREEN}Proceed with quick scan? {Colors.LIME}(y/n): {Colors.RESET}", ['y', 'n', 'Y', 'N'])
        
        if proceed.lower() == 'y':
            config = {
                'scan_type': 'ping',
                'networks': None,  # Auto-detect
                'enable_wireless': False,
                'enable_passive': True,
                'verbose': True
            }
            self.run_scan(config)
        else:
            print("Scan cancelled.")
        
        self.pause()
    
    def advanced_network_scanning(self):
        """Menu option 2: Advanced network scanning options"""
        self.clear_screen()
        self.print_banner()
        print("\n🎯 ADVANCED NETWORK SCANNING")
        print("="*50)
        
        # Choose scan type
        print("\nScan Types:")
        print("1. Ping Sweep (Fast)")
        print("2. SYN Scan (Port discovery)")
        print("3. Comprehensive (Full nmap scan)")
        print("4. Fast Scan (Common ports)")
        
        scan_choice = self.get_user_choice("Select scan type (1-4): ", ['1', '2', '3', '4'])
        scan_types = {'1': 'ping', '2': 'syn', '3': 'comprehensive', '4': 'fast'}
        scan_type = scan_types[scan_choice]
        
        # Network range
        print("\nNetwork Range Options:")
        print("1. Auto-detect local networks")
        print("2. Specify custom network range")
        
        range_choice = self.get_user_choice("Select network range (1-2): ", ['1', '2'])
        
        networks = None
        if range_choice == '2':
            network_input = self.get_user_choice("Enter network range (e.g., 192.168.1.0/24): ")
            networks = [network_input]
        
        # Wireless option
        wireless = self.get_user_choice("Include wireless discovery? (y/n): ", ['y', 'n', 'Y', 'N'])
        enable_wireless = wireless.lower() == 'y'
        
        print(f"\nConfiguration Summary:")
        print(f"  Scan Type: {scan_type}")
        print(f"  Networks: {networks if networks else 'Auto-detect'}")
        print(f"  Wireless: {'Enabled' if enable_wireless else 'Disabled'}")
        
        proceed = self.get_user_choice("\nProceed with scan? (y/n): ", ['y', 'n', 'Y', 'N'])
        
        if proceed.lower() == 'y':
            config = {
                'scan_type': scan_type,
                'networks': networks,
                'enable_wireless': enable_wireless,
                'enable_passive': True,
                'verbose': True
            }
            self.run_scan(config)
        else:
            print("Scan cancelled.")
        
        self.pause()
    
    def passive_discovery_only(self):
        """Menu option 3: Passive discovery methods only"""
        self.clear_screen()
        self.print_banner()
        print("\n📡 PASSIVE DISCOVERY ONLY")
        print("="*50)
        print("This scan uses only passive methods:")
        print("• ARP table analysis")
        print("• DNS enumeration")
        print("• Network connection analysis")
        print("• No active network scanning")
        
        proceed = self.get_user_choice("Proceed with passive scan? (y/n): ", ['y', 'n', 'Y', 'N'])
        
        if proceed.lower() == 'y':
            config = {
                'scan_type': 'ping',  # Minimal active scanning
                'networks': ['127.0.0.1/32'],  # Just localhost
                'enable_wireless': False,
                'enable_passive': True,
                'verbose': True
            }
            self.run_scan(config)
        else:
            print("Scan cancelled.")
        
        self.pause()
    
    def wireless_discovery(self):
        """Menu option 4: Wireless discovery"""
        self.clear_screen()
        self.print_banner()
        print("\n📶 WIRELESS DISCOVERY")
        print("="*50)
        print("This scan focuses on wireless devices:")
        print("• WiFi network discovery")
        print("• Bluetooth device discovery")
        print("• Minimal network scanning")
        
        print("\nNote: Some wireless features may require root privileges.")
        
        proceed = self.get_user_choice("Proceed with wireless scan? (y/n): ", ['y', 'n', 'Y', 'N'])
        
        if proceed.lower() == 'y':
            config = {
                'scan_type': 'ping',
                'networks': None,
                'enable_wireless': True,
                'enable_passive': False,
                'verbose': True
            }
            self.run_scan(config)
        else:
            print("Scan cancelled.")
        
        self.pause()
    
    def off_network_discovery(self):
        """Menu option 5: Off-network device discovery"""
        self.clear_screen()
        self.print_banner()
        print("\n⭐ OFF-NETWORK DEVICE DISCOVERY")
        print("="*50)
        print("This scan focuses on discovering devices NOT connected to your network:")
        print("")
        print("Discovery Methods:")
        print("• 📶 WiFi Access Points (all networks in range)")
        print("• 🔵 Bluetooth Devices (nearby devices, paired or unpaired)")
        print("• 🌐 DNS Infrastructure Enumeration")
        print("• 🔍 Cross-Subnet Network Scanning")
        print("• 📡 Remote Connection Analysis")
        print("")
        print("This scan will:")
        print("1. Discover ALL WiFi networks in range (not just connected ones)")
        print("2. Find Bluetooth devices in proximity")
        print("3. Perform DNS enumeration across different network segments")
        print("4. Analyze remote connections and gateways")
        print("5. Scan common cross-network ranges")
        print("")
        print("⚠️  Note: Some features may require root privileges for full functionality.")
        
        proceed = self.get_user_choice("Proceed with off-network discovery? (y/n): ", ['y', 'n', 'Y', 'N'])
        
        if proceed.lower() == 'y':
            # Ask for additional network ranges to scan
            print("\nAdditional Options:")
            add_ranges = self.get_user_choice("Scan additional network ranges? (y/n): ", ['y', 'n', 'Y', 'N'])
            
            additional_networks = []
            if add_ranges.lower() == 'y':
                print("Common off-network ranges to try:")
                print("1. 192.168.0.0/16 (Common home/office networks)")
                print("2. 10.0.0.0/8 (Corporate networks)")
                print("3. 172.16.0.0/12 (Private networks)")
                print("4. Custom range")
                
                range_choice = self.get_user_choice("Select range (1-4, or 'none'): ")
                
                if range_choice == '1':
                    additional_networks = ['192.168.0.0/16']
                elif range_choice == '2':
                    additional_networks = ['10.0.0.0/16']  # Scan smaller subset for speed
                elif range_choice == '3':
                    additional_networks = ['172.16.0.0/16']  # Scan smaller subset
                elif range_choice == '4':
                    custom = self.get_user_choice("Enter custom range (e.g., 172.20.0.0/24): ")
                    if custom:
                        additional_networks = [custom]
            
            config = {
                'scan_type': 'ping',  # Fast scanning for off-network
                'networks': additional_networks if additional_networks else None,
                'enable_wireless': True,  # Essential for off-network discovery
                'enable_passive': True,   # Essential for DNS/connection analysis
                'verbose': True
            }
            
            print("\n🚀 Starting Off-Network Device Discovery...")
            print("This may take a few minutes depending on range size.")
            self.run_scan(config)
        else:
            print("Scan cancelled.")
        
        self.pause()
    
    def custom_network_range_scan(self):
        """Menu option 5: Custom network range scanning"""
        self.clear_screen()
        self.print_banner()
        print("\n🎯 CUSTOM NETWORK RANGE SCAN")
        print("="*50)
        
        networks = []
        while True:
            print(f"\nCurrent network ranges: {networks if networks else 'None'}")
            print("\nOptions:")
            print("1. Add network range")
            print("2. Remove network range")
            print("3. Clear all ranges")
            print("4. Start scan")
            print("5. Back to main menu")
            
            choice = self.get_user_choice("Select option (1-5): ", ['1', '2', '3', '4', '5'])
            
            if choice == '1':
                network = self.get_user_choice("Enter network range (e.g., 192.168.1.0/24): ")
                if network:
                    networks.append(network)
                    print(f"Added: {network}")
            
            elif choice == '2':
                if networks:
                    print("\nCurrent ranges:")
                    for i, net in enumerate(networks, 1):
                        print(f"  {i}. {net}")
                    try:
                        idx = int(self.get_user_choice("Enter number to remove: ")) - 1
                        if 0 <= idx < len(networks):
                            removed = networks.pop(idx)
                            print(f"Removed: {removed}")
                        else:
                            print("Invalid selection.")
                    except ValueError:
                        print("Invalid input.")
                else:
                    print("No ranges to remove.")
            
            elif choice == '3':
                networks.clear()
                print("All ranges cleared.")
            
            elif choice == '4':
                if not networks:
                    print("No network ranges specified. Add at least one range.")
                    continue
                
                scan_type = self.get_user_choice("Scan type (ping/syn/comprehensive/fast): ", 
                                               ['ping', 'syn', 'comprehensive', 'fast'])
                
                wireless = self.get_user_choice("Include wireless? (y/n): ", ['y', 'n', 'Y', 'N'])
                
                config = {
                    'scan_type': scan_type,
                    'networks': networks,
                    'enable_wireless': wireless.lower() == 'y',
                    'enable_passive': True,
                    'verbose': True
                }
                self.run_scan(config)
                break
            
            elif choice == '5':
                return
        
        self.pause()
    
    def comprehensive_scan(self):
        """Menu option 6: Comprehensive all-methods scan"""
        self.clear_screen()
        self.print_banner()
        print("\n🚀 COMPREHENSIVE ALL-METHODS SCAN")
        print("="*50)
        print("This scan uses ALL available discovery methods:")
        print("• Comprehensive nmap scanning")
        print("• All passive discovery techniques")
        print("• Wireless network and Bluetooth discovery")
        print("• Auto-detected network ranges")
        print("\nWARNING: This scan may take several minutes to complete.")
        print("Root privileges recommended for full functionality.")
        
        proceed = self.get_user_choice("Proceed with comprehensive scan? (y/n): ", ['y', 'n', 'Y', 'N'])
        
        if proceed.lower() == 'y':
            config = {
                'scan_type': 'comprehensive',
                'networks': None,  # Auto-detect
                'enable_wireless': True,
                'enable_passive': True,
                'verbose': True
            }
            self.run_scan(config)
        else:
            print("Scan cancelled.")
        
        self.pause()
    
    def vulnerability_analysis(self):
        """Menu option 8: Vulnerability analysis of discovered devices"""
        self.clear_screen()
        self.print_banner()
        print("\n🔥 VULNERABILITY ANALYSIS")
        print("="*50)
        
        if not self.last_results:
            print("No previous scan results available for vulnerability analysis.")
            print("Please run a network discovery scan first.")
            self.pause()
            return
        
        devices = self.last_results.get("devices", [])
        if not devices:
            print("No devices found in last scan results.")
            self.pause()
            return
        
        print(f"Found {len(devices)} devices from last scan to analyze for vulnerabilities.")
        print("")
        print("This analysis will:")
        print("• 🎯 Identify potential vulnerabilities based on open ports")
        print("• 💻 Analyze operating system and service weaknesses")
        print("• 🔍 Suggest specific exploitation tools and techniques")
        print("• 📈 Generate risk assessments and prioritization")
        print("• 📝 Provide actionable security recommendations")
        print("")
        print("Analysis includes:")
        print("- Port-based vulnerability identification")
        print("- OS-specific exploit suggestions")
        print("- Device type security assessment")
        print("- Metasploit module recommendations")
        print("- Kali Linux tool suggestions")
        print("- Custom enumeration commands")
        print("")
        
        proceed = self.get_user_choice("Proceed with vulnerability analysis? (y/n): ", ['y', 'n', 'Y', 'N'])
        
        if proceed.lower() == 'y':
            print("\n📊 Starting vulnerability analysis...")
            print("This may take a moment to analyze all discovered devices.")
            print()
            
            try:
                # Perform vulnerability analysis
                vuln_results = self.discovery_tool.analyze_vulnerabilities(self.last_results)
                
                if vuln_results:
                    # Display vulnerability summary
                    self.discovery_tool.print_vulnerability_summary(vuln_results)
                    
                    # Ask if user wants full report
                    full_report = self.get_user_choice("\nView full vulnerability report? (y/n): ", ['y', 'n', 'Y', 'N'])
                    
                    if full_report.lower() == 'y':
                        print("\n" + "="*80)
                        print("FULL VULNERABILITY ASSESSMENT REPORT")
                        print("="*80)
                        print(vuln_results["security_report"])
                    
                    # Ask about exporting vulnerability results
                    export_vuln = self.get_user_choice("\nExport vulnerability analysis results? (y/n): ", ['y', 'n', 'Y', 'N'])
                    
                    if export_vuln.lower() == 'y':
                        filename = self.get_user_choice("Enter filename prefix (default: vulnerability_analysis): ")
                        if not filename:
                            filename = "vulnerability_analysis"
                        
                        try:
                            # Export vulnerability results
                            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                            vuln_file = f"{filename}_{timestamp}.json"
                            report_file = f"{filename}_report_{timestamp}.txt"
                            
                            with open(vuln_file, 'w') as f:
                                json.dump(vuln_results, f, indent=2, default=str)
                            
                            with open(report_file, 'w') as f:
                                f.write(vuln_results["security_report"])
                            
                            print(f"\n✅ Vulnerability analysis exported to:")
                            print(f"  JSON data: {vuln_file}")
                            print(f"  Full report: {report_file}")
                            
                        except Exception as e:
                            print(f"\nExport failed: {e}")
                    
                    # Show exploit suggestions for high-risk devices
                    if vuln_results["exploit_suggestions"]:
                        show_exploits = self.get_user_choice("\nView detailed exploit suggestions? (y/n): ", ['y', 'n', 'Y', 'N'])
                        
                        if show_exploits.lower() == 'y':
                            self.show_exploit_suggestions(vuln_results["exploit_suggestions"])
                
                else:
                    print("\nVulnerability analysis failed. Please check that vulnerability_analyzer.py is available.")
                    
            except Exception as e:
                print(f"\nError during vulnerability analysis: {e}")
        else:
            print("Vulnerability analysis cancelled.")
        
        self.pause()
    
    def show_exploit_suggestions(self, exploit_suggestions: List[Dict]):
        """Display detailed exploit suggestions for high-risk devices"""
        print("\n" + "="*70)
        print("🔥 DETAILED EXPLOIT SUGGESTIONS")
        print("="*70)
        
        for i, suggestion in enumerate(exploit_suggestions, 1):
            device = suggestion["device"]
            risk_level = suggestion["risk_level"]
            suggestions = suggestion["suggestions"]
            
            print(f"\n{i}. TARGET: {device} [RISK: {risk_level.upper()}]")
            print("-" * 50)
            
            # Enumeration commands
            enum_cmds = suggestions.get("enumeration_commands", [])
            if enum_cmds:
                print("\n🔍 ENUMERATION COMMANDS:")
                for j, cmd in enumerate(enum_cmds[:5], 1):  # Show top 5
                    print(f"  {j}. {cmd}")
            
            # Exploit commands
            exploit_cmds = suggestions.get("exploit_commands", [])
            if exploit_cmds:
                print("\n⚔️ EXPLOIT COMMANDS:")
                for j, cmd in enumerate(exploit_cmds, 1):
                    print(f"  {j}. {cmd}")
            
            # Metasploit modules
            msf_modules = suggestions.get("metasploit_modules", [])
            if msf_modules:
                print("\n🎯 METASPLOIT MODULES:")
                for j, module in enumerate(msf_modules, 1):
                    print(f"  {j}. {module}")
            
            # Post-exploitation
            post_exploit = suggestions.get("post_exploitation", [])
            if post_exploit:
                print("\n💼 POST-EXPLOITATION:")
                for j, action in enumerate(post_exploit, 1):
                    print(f"  {j}. {action}")
        
        print("\n" + "="*70)
        print("⚠️  IMPORTANT: Only use these suggestions on systems you own or have permission to test!")
        print("="*70)
    
    def view_last_results(self):
        """Menu option 7: View last scan results"""
        self.clear_screen()
        self.print_banner()
        print("\n📊 LAST SCAN RESULTS")
        print("="*50)
        
        if not self.last_results:
            print("No previous scan results available.")
            print("Run a scan first to see results here.")
        else:
            self.discovery_tool.print_results(self.last_results)
        
        self.pause()
    
    def export_results(self):
        """Menu option 8: Export results"""
        self.clear_screen()
        self.print_banner()
        print("\n💾 EXPORT RESULTS")
        print("="*50)
        
        if not self.last_results:
            print("No scan results to export.")
            print("Run a scan first to generate results.")
            self.pause()
            return
        
        print("Export Options:")
        print("1. JSON format")
        print("2. CSV format")
        print("3. Both JSON and CSV")
        
        export_choice = self.get_user_choice("Select export format (1-3): ", ['1', '2', '3'])
        
        filename = self.get_user_choice("Enter filename prefix (default: network_scan): ")
        if not filename:
            filename = "network_scan"
        
        try:
            if export_choice in ['1', '3']:
                json_file = f"{filename}.json"
                with open(json_file, 'w') as f:
                    json.dump(self.last_results, f, indent=2, default=str)
                print(f"✓ Results exported to: {json_file}")
            
            if export_choice in ['2', '3']:
                csv_file = f"{filename}_devices.csv"
                if self.discovery_tool:
                    self.discovery_tool.export_results(self.last_results, filename)
                    print(f"✓ Device data exported to: {csv_file}")
            
            print("\nExport completed successfully!")
            
        except Exception as e:
            print(f"Export failed: {e}")
        
        self.pause()
    
    def scan_history(self):
        """Menu option 9: View scan history"""
        self.clear_screen()
        self.print_banner()
        print("\n📜 SCAN HISTORY")
        print("="*50)
        
        if not self.scan_history:
            print("No scan history available.")
        else:
            print(f"Total scans performed: {len(self.scan_history)}")
            print("\nRecent scans:")
            print("-" * 80)
            
            for i, scan in enumerate(self.scan_history[-10:], 1):  # Show last 10 scans
                timestamp = scan['timestamp']
                device_count = scan['device_count']
                network_count = scan['network_count']
                scan_type = scan['config'].get('scan_type', 'unknown')
                
                print(f"{i:2d}. {timestamp[:19]} | {scan_type:12} | "
                      f"Devices: {device_count:3d} | Networks: {network_count:2d}")
        
        self.pause()
    
    def tool_configuration(self):
        """Menu option 10: Tool configuration and system info"""
        self.clear_screen()
        self.print_banner()
        print("\n⚙️ TOOL CONFIGURATION")
        print("="*50)
        
        print("System Information:")
        print(f"  Operating System: {os.name}")
        print(f"  Python Version: {sys.version.split()[0]}")
        print(f"  Current User: {os.getenv('USER', 'unknown')}")
        print(f"  Root Privileges: {'Yes' if os.geteuid() == 0 else 'No'}")
        
        print("\nTool Dependencies:")
        tools = ['nmap', 'masscan', 'iwlist', 'hcitool', 'arp']
        for tool in tools:
            try:
                result = subprocess.run(['which', tool], capture_output=True, text=True)
                status = "✓ Available" if result.returncode == 0 else "✗ Not found"
                path = result.stdout.strip() if result.returncode == 0 else ""
                print(f"  {tool:10}: {status:12} {path}")
            except:
                print(f"  {tool:10}: ✗ Error checking")
        
        print("\nPython Dependencies:")
        try:
            import netifaces
            print("  netifaces : ✓ Available")
        except ImportError:
            print("  netifaces : ✗ Not available (using fallback)")
        
        print("\nRecommended Actions:")
        if os.geteuid() != 0:
            print("  • Run with 'sudo' for full wireless and raw socket capabilities")
        print("  • Install missing tools using: apt install <tool-name>")
        print("  • Ensure wireless interface is available for WiFi scanning")
        
        self.pause()
    
    def show_help(self):
        """Menu option 11: Help and documentation"""
        self.clear_screen()
        self.print_banner()
        print("\n📚 HELP & DOCUMENTATION")
        print("="*50)
        
        help_text = """
NETWORK DISCOVERY METHODS:

1. Active Network Scanning:
   • Nmap ping sweeps for host discovery
   • Port scanning to identify services
   • OS fingerprinting and service detection
   • Can discover devices on remote subnets

2. Passive Discovery:
   • ARP table analysis for recent connections
   • DNS reverse lookups for hostname resolution
   • Network connection analysis for active sessions
   • No packets sent to target networks

3. Wireless Discovery:
   • WiFi access point scanning
   • Bluetooth device discovery
   • Detects devices in physical proximity

SCAN TYPES:
   • ping: Fast host discovery (recommended)
   • syn: TCP SYN scan for port detection
   • comprehensive: Full nmap scan with all features
   • fast: Quick scan of common ports only

DETECTING OFF-NETWORK DEVICES:
   • Network range scanning across subnets
   • DNS infrastructure enumeration
   • Wireless devices in physical range
   • Analysis of gateway communication

PRIVILEGES:
   • Basic scans work without root
   • Root access enables raw sockets and wireless features
   • Some tools may require specific permissions

FILES:
   • Results can be exported to JSON and CSV formats
   • Scan history is maintained during session
   • Configuration is displayed before each scan
        """
        
        print(help_text)
        self.pause()
    
    def run(self):
        """Main application loop"""
        try:
            while True:
                self.clear_screen()
                self.print_banner()
                
                # Show system status with green colors
                user_info = f"{Colors.GREEN}User: {Colors.LIME}{os.getenv('USER', 'unknown')}{Colors.RESET}"
                root_status = f" {Colors.RED}(ROOT){Colors.RESET}" if os.geteuid() == 0 else f" {Colors.YELLOW}(USER){Colors.RESET}"
                scan_count = f"{Colors.GREEN}Scans: {Colors.LIME}{len(self.scan_history)}{Colors.RESET}"
                
                print(f"\n{Colors.MATRIX_GREEN}Status: {user_info}{root_status} {Colors.GREEN}| {scan_count}{Colors.RESET}")
                
                self.print_main_menu()
                
                choice = self.get_user_choice("Select option (0-13): ")
                
                if choice == '0':
                    print("\nThank you for using Network Discovery Tool!")
                    print("Stay safe and scan responsibly! 🔒")
                    break
                elif choice == '1':
                    self.quick_local_scan()
                elif choice == '2':
                    self.advanced_network_scanning()
                elif choice == '3':
                    self.passive_discovery_only()
                elif choice == '4':
                    self.wireless_discovery()
                elif choice == '5':
                    self.off_network_discovery()
                elif choice == '6':
                    self.custom_network_range_scan()
                elif choice == '7':
                    self.comprehensive_scan()
                elif choice == '8':
                    self.vulnerability_analysis()
                elif choice == '9':
                    self.view_last_results()
                elif choice == '10':
                    self.export_results()
                elif choice == '11':
                    self.scan_history()
                elif choice == '12':
                    self.tool_configuration()
                elif choice == '13':
                    self.show_help()
                else:
                    print("Invalid choice. Please select a number from 0-13.")
                    self.pause()
                    
        except KeyboardInterrupt:
            print("\n\nGoodbye! 👋")
            sys.exit(0)

def main():
    """Main entry point"""
    print("Initializing Network Discovery Tool...")
    
    # Check if the main discovery module exists
    if not os.path.exists('network_discovery.py'):
        print("Error: network_discovery.py not found in current directory")
        print("Please ensure both files are in the same directory")
        sys.exit(1)
    
    # Start the interactive menu
    app = InteractiveNetworkDiscovery()
    app.run()

if __name__ == "__main__":
    main()