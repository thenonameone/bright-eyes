# Bright Eyes 👼✨

**Advanced Network Discovery & Vulnerability Analysis Tool**

Bright Eyes is a comprehensive cybersecurity toolkit designed for network discovery, vulnerability analysis, and security assessment. Built for Kali Linux and other penetration testing distributions, it combines multiple discovery methods with an intuitive interface featuring a beautiful 16-bit ASCII angel.

```
████████████████████████████████████████████████████████████████████████████
██                          👼 BRIGHT EYES 👼                          ██
██                               ✨✨✨                               ██
██                          ✨████████✨                          ██
██                      ✨██████████✨                      ██
██                   ✨██████████████✨                   ██
██                 ✨████████████████████✨                 ██
██               ✨██████████████████████✨               ██
██             ██████████████████████████████             ██
██            ████████████████████████████████            ██
████████████████████████████████████████████████████████████████████████████
```

## ✨ Features

### 🌐 Network Discovery
- **Multi-Method Scanning**: Ping, SYN, comprehensive, and fast scan types
- **Network Range Detection**: Automatic detection of local networks
- **Custom Target Support**: Specify custom IP ranges and networks
- **Wireless Device Discovery**: Detect wireless devices and access points
- **Service Enumeration**: Identify running services and open ports

### 🔥 Vulnerability Analysis
- **CVE Database Integration**: Cross-reference services with known vulnerabilities
- **Risk Assessment**: Automated risk scoring and prioritization
- **Exploit Suggestions**: Recommend specific exploits for discovered vulnerabilities
- **Security Reporting**: Generate comprehensive security reports

### 📡 Off-Network Discovery
- **Passive Discovery**: Monitor network traffic without active scanning
- **Device Fingerprinting**: Identify devices through passive analysis
- **Network Mapping**: Build network topology maps
- **Traffic Analysis**: Analyze network patterns and behaviors

### 🛠️ Tool Integration
- **Kali Tools**: Seamless integration with nmap, masscan, and other tools
- **Export Formats**: JSON, CSV, and console output options
- **Command Line Interface**: Full CLI support with extensive options
- **Interactive Menu**: User-friendly menu-driven interface

## 🚀 Installation

### Prerequisites
- **Operating System**: Kali Linux (recommended) or any Linux distribution
- **Python**: Python 3.6+ required
- **Network Tools**: nmap, masscan (automatically installed on Kali)
- **Permissions**: Some features require root privileges

### Quick Install
```bash
# Clone the repository
git clone https://github.com/thenonameone/bright-eyes.git
cd bright-eyes

# Install dependencies
pip3 install -r requirements.txt

# Make executable
chmod +x bright-eyes

# Install globally (optional)
sudo cp bright-eyes /usr/local/bin/
```

### Manual Setup
```bash
# Download all files to a directory
mkdir bright-eyes && cd bright-eyes

# Copy all Python files to the directory
# Ensure all files are executable
chmod +x *.py bright-eyes
```

## 📖 Usage

### Interactive Mode (Recommended)
```bash
# Launch interactive menu
./bright-eyes

# Or if installed globally
bright-eyes
```

### Command Line Interface
```bash
# Quick network scan
./bright-eyes --scan

# Comprehensive scan with all methods
./bright-eyes --comprehensive

# Scan specific network
./bright-eyes --scan -n 192.168.1.0/24 -v

# Vulnerability analysis demo
./bright-eyes --vulnerabilities

# Off-network device discovery
./bright-eyes --off-network

# Export results
./bright-eyes --comprehensive -o security_scan
```

### Advanced Examples
```bash
# SYN scan with verbose output
./bright-eyes --scan -t syn -v

# Multiple network ranges
./bright-eyes --scan -n 192.168.1.0/24 -n 10.0.0.0/24

# Passive discovery only
./bright-eyes --passive

# Wireless device discovery
./bright-eyes --wireless

# Full help
./bright-eyes --help
```

## 📋 Menu Options

### Interactive Menu
1. **Quick Local Network Scan** - Fast scan of local network
2. **Advanced Network Scanning** - Detailed scanning with options
3. **Passive Discovery Only** - Monitor without active scanning
4. **Wireless Discovery** - Find wireless devices and APs
5. **Off-Network Device Discovery** ⭐ - Advanced passive techniques
6. **Custom Network Range Scan** - Specify custom ranges
7. **Comprehensive All-Methods Scan** - Use all discovery methods
8. **Vulnerability Analysis** 🔥 - Security assessment and CVE lookup
9. **View Last Scan Results** - Review previous scan data
10. **Export Results** - Save data in various formats
11. **Scan History** - View scanning history
12. **Tool Configuration** - Configure scanning parameters
13. **Help & Documentation** - Built-in help system

## 🔧 Configuration

### Scan Types
- **ping**: Basic ping-based discovery (fast)
- **syn**: SYN port scanning (moderate)
- **comprehensive**: Full port and service scan (thorough)
- **fast**: Quick port scan (balanced)

### Output Formats
- **console**: Terminal output with colors
- **json**: Machine-readable JSON format
- **csv**: Spreadsheet-compatible CSV format
- **all**: Generate all formats

### Network Ranges
- Auto-detection of local networks
- Support for CIDR notation (e.g., 192.168.1.0/24)
- Multiple network ranges in single scan
- IPv4 and IPv6 support

## 📊 Sample Output

### Network Discovery Results
```
🌐 NETWORK DISCOVERY RESULTS
═══════════════════════════════════════════════════════════════════

📊 SUMMARY
Total devices discovered: 15
Total networks scanned: 3
Active hosts: 12
Services identified: 45

🔍 DISCOVERED DEVICES
┌─────────────────┬──────────────────┬─────────────────┬──────────────────┐
│ IP Address      │ Hostname         │ MAC Address     │ Services         │
├─────────────────┼──────────────────┼─────────────────┼──────────────────┤
│ 192.168.1.1     │ router.local     │ aa:bb:cc:dd:ee  │ 80,443,22        │
│ 192.168.1.100   │ desktop-pc       │ 11:22:33:44:55  │ 135,445,3389     │
└─────────────────┴──────────────────┴─────────────────┴──────────────────┘
```

### Vulnerability Analysis
```
🔥 VULNERABILITY ANALYSIS RESULTS
═══════════════════════════════════════════════════════════════════

🚨 CRITICAL VULNERABILITIES FOUND: 3
⚠️  HIGH VULNERABILITIES FOUND: 7
📊 MEDIUM VULNERABILITIES FOUND: 12

🎯 TOP PRIORITY TARGETS:
1. 192.168.1.100 - Windows RDP (CVE-2019-0708) - CRITICAL
2. 192.168.1.50 - Apache 2.4.29 (CVE-2021-41773) - HIGH
3. 192.168.1.25 - SSH OpenSSH 7.4 (CVE-2020-14145) - MEDIUM
```

## 🛡️ Security Features

### Ethical Usage
- Built for authorized penetration testing
- Includes usage warnings and confirmations
- Supports responsible disclosure practices
- Educational and professional use focused

### Safety Measures
- Non-destructive scanning by default
- Rate limiting to prevent network overload
- Detailed logging for audit trails
- User confirmation for potentially intrusive actions

## 📚 File Structure

```
bright-eyes/
├── bright-eyes                 # Main executable
├── network_discovery.py        # Core discovery engine
├── network_discovery_menu.py   # Interactive menu system
├── vulnerability_analyzer.py   # Vulnerability analysis engine
├── off_network_demo.py        # Off-network discovery demos
├── vuln_exploit_demo.py       # Vulnerability demonstration
├── requirements.txt           # Python dependencies
└── README.md                 # This file
```

## 🔍 Dependencies

- **python3** (3.6+)
- **nmap** - Network scanning
- **masscan** - High-speed port scanner
- **python3-scapy** - Packet manipulation
- **requests** - HTTP requests for API calls
- **colorama** - Terminal color support
- **netifaces** - Network interface detection
- **psutil** - System and process utilities

## 🤝 Contributing

Contributions are welcome! Please ensure all contributions follow ethical guidelines and are intended for legitimate security testing purposes.

### Development Guidelines
1. Test all changes thoroughly
2. Maintain compatibility with Kali Linux
3. Follow Python PEP 8 style guidelines
4. Include appropriate error handling
5. Document new features clearly

### Reporting Issues
- Use GitHub Issues for bug reports
- Include system information and error logs
- Provide steps to reproduce issues
- Suggest improvements and new features

## ⚠️ Legal Disclaimer

**IMPORTANT**: This tool is designed for authorized penetration testing and security research only. Users are responsible for:

- Obtaining proper authorization before scanning networks
- Complying with all applicable laws and regulations
- Using the tool ethically and responsibly
- Not using the tool for malicious purposes

Unauthorized network scanning may violate computer crime laws. Always ensure you have explicit permission before scanning networks that you do not own.

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👨‍💻 Author

**thenonameone** - *Initial work and development*

## 🙏 Acknowledgments

- Kali Linux team for the excellent penetration testing platform
- nmap developers for the powerful network scanning engine
- Python community for excellent libraries and tools
- Security researchers who make tools like this possible

## 📈 Roadmap

### Upcoming Features
- [ ] Web-based dashboard interface
- [ ] Database integration for scan history
- [ ] Advanced reporting with charts
- [ ] Integration with vulnerability databases
- [ ] Custom plugin system
- [ ] Docker container support
- [ ] API endpoints for automation

### Version History
- **v1.0.0** - Initial release with 16-bit angel art
- **v0.9.0** - Beta version with core functionality
- **v0.8.0** - Alpha version with basic scanning

---

**Stay vigilant, scan responsibly! 👼✨🔍**