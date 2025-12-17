# Advanced Network Port Scanner

A lightweight, concurrent network port scanner built in Python for security assessment and network auditing.

## Features

 **Concurrent Scanning** - Uses ThreadPoolExecutor for fast, parallel port scanning  
 **Banner Grabbing** - Attempts to identify services by capturing response banners  
 **Service Detection** - Recognizes common services (SSH, HTTP, MySQL, etc.)  
 **Subnet Support** - Scan entire subnets using CIDR notation (e.g., 192.168.1.0/24)  
 **Smart Scanning** - Randomized port order and configurable delays to avoid rate limiting  
 **Port Status Detection** - Distinguishes between open, closed, and filtered ports  
 **Flexible Port Specification** - Scan ranges, lists, or individual ports  

## Requirements

- Python 3.7+
- No external dependencies (uses only standard library)

## Installation

```bash
# Clone or download the scanner
cd network-port-scanner

# No installation needed - pure Python!
```

## Usage

### Basic Examples

```bash
# Scan common ports on a single host
python port_scanner.py scanme.nmap.org -p 1-1000

# Scan specific ports
python port_scanner.py example.com -p 22,80,443,8080

# Scan a subnet
python port_scanner.py 192.168.1.0/24 -p 80,443

# Scan with delay to avoid rate limiting
python port_scanner.py target.com -p 1-100 --delay 0.01

# Scan top 20 common ports
python port_scanner.py scanme.nmap.org -p 21,22,23,25,53,80,110,143,443,445,3306,3389,5432,6379,8080
```

### Command-Line Options

```
positional arguments:
  target                Target host or subnet (e.g., scanme.nmap.org or 192.168.1.0/24)

optional arguments:
  -h, --help            Show help message
  -p, --ports PORTS     Ports to scan (e.g., 80, 1-1000, 22,80,443)
  -t, --timeout TIMEOUT Connection timeout in seconds (default: 1.0)
  -d, --delay DELAY     Delay between scans in seconds (default: 0.0)
  -w, --workers WORKERS Maximum concurrent workers (default: 100)
  --no-randomize        Disable port randomization
```

## How It Works

### 1. **Port Scanning**
The scanner uses TCP socket connections to test if ports are open:
- **Open**: Connection successful (service is listening)
- **Closed**: Connection refused (no service on that port)
- **Filtered**: Connection timeout (firewall may be blocking)

### 2. **Concurrency**
Uses Python's `ThreadPoolExecutor` to scan multiple ports simultaneously:
- Default: 100 concurrent workers
- Dramatically speeds up scanning (1000 ports in seconds vs. minutes)

### 3. **Banner Grabbing**
After connecting to an open port, the scanner attempts to:
- Send protocol-specific requests (e.g., HTTP GET for web servers)
- Capture the service's response banner
- Extract service version and identification info

### 4. **Service Detection**
Maps common ports to known services:
- Port 22 → SSH
- Port 80 → HTTP
- Port 443 → HTTPS
- Port 3306 → MySQL
- And many more...

### 5. **Smart Scanning**
- **Randomization**: Scans ports in random order to avoid pattern detection
- **Delays**: Configurable delays between scans to avoid triggering rate limits
- **Timeouts**: Adjustable connection timeouts for different network conditions

## Example Output

```
[*] Scanning 1 host(s) on 1000 port(s)
[*] Timeout: 1.0s | Delay: 0.0s | Randomize: True
--------------------------------------------------------------------------------

[*] Scanning host: scanme.nmap.org
[+] Found 3 open port(s) on scanme.nmap.org
    Port    22 | SSH             | OPEN | Banner: SSH-2.0-OpenSSH_7.4
    Port    80 | HTTP            | OPEN | Banner: HTTP/1.1 200 OK
    Port   443 | HTTPS           | OPEN

================================================================================
[*] Scan completed in 12.34 seconds
[*] Total ports scanned: 1000
[*] Open ports found: 3
================================================================================
```

## Code Structure

```
# Main components:

class ScanResult:
    # Data class for storing scan results
    - host, port, status, service, banner

class PortScanner:
    # Main scanner class
    
    parse_target()           # Parse host/subnet input
    parse_ports()            # Parse port specification
    scan_port()              # Scan single port
    grab_banner()            # Attempt banner grabbing
    scan_host_concurrent()   # Concurrent port scanning
    scan()                   # Main scan orchestration
```

## Security & Ethics

 **Important Legal Notice**:
- Only scan systems you own or have explicit permission to test
- Unauthorized port scanning may be illegal in your jurisdiction
- Use responsibly for legitimate security assessments only
- Some networks may block or ban aggressive scanning

## Use Cases

1. **Security Auditing** - Identify exposed services on your infrastructure
2. **Penetration Testing** - Reconnaissance phase of authorized security assessments
3. **Network Troubleshooting** - Verify firewall rules and service availability
4. **Compliance Checking** - Ensure only authorized services are exposed
5. **Learning** - Understand network protocols and socket programming

## Limitations

- **TCP Only**: Does not scan UDP ports
- **Basic Detection**: Service identification is based on common ports and banners
- **No OS Detection**: Unlike Nmap, doesn't fingerprint operating systems
- **Rate Limiting**: Aggressive scanning may trigger IDS/IPS systems

## Advanced Customization

You can modify the code to:
- Add more service signatures to `COMMON_PORTS`
- Implement UDP scanning
- Add output formats (JSON, CSV, XML)
- Integrate with logging systems
- Add more sophisticated banner analysis
- Implement stealth scanning techniques

## Troubleshooting

**Slow scanning?**
- Decrease timeout: `-t 0.5`
- Increase workers: `-w 200`

**Getting blocked?**
- Add delays: `-d 0.05`
- Reduce workers: `-w 50`

**Permission errors?**
- Some ports require root/admin privileges
- Run with appropriate permissions if needed

## License

This tool is provided for educational and authorized security testing purposes only.

## Contributing

Feel free to enhance the scanner with:
- Additional service detection signatures
- Better banner parsing
- Output format options
- Performance optimizations
