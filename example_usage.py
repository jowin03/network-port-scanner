"""
Example usage of the PortScanner class
Demonstrates how to use the scanner programmatically
"""

from port_scanner import PortScanner, ScanResult


def example_basic_scan():
    """Example: Basic port scan on a single host"""
    print("=" * 80)
    print("Example 1: Basic Scan")
    print("=" * 80)
    
    scanner = PortScanner(timeout=1.0)
    results = scanner.scan('scanme.nmap.org', '22,80,443')
    
    # Process results
    open_ports = [r for r in results if r.status == 'open']
    print(f"\nFound {len(open_ports)} open ports")


def example_range_scan():
    """Example: Scan a range of ports"""
    print("\n" + "=" * 80)
    print("Example 2: Port Range Scan")
    print("=" * 80)
    
    scanner = PortScanner(timeout=0.5, randomize=True)
    results = scanner.scan('scanme.nmap.org', '1-100')
    
    # Filter and display open ports
    for result in results:
        if result.status == 'open':
            print(f"Port {result.port}: {result.service}")


def example_subnet_scan():
    """Example: Scan a subnet (use with caution!)"""
    print("\n" + "=" * 80)
    print("Example 3: Subnet Scan")
    print("=" * 80)
    
    # WARNING: Only scan networks you own or have permission to scan
    # This example uses a small subnet for demonstration
    
    scanner = PortScanner(timeout=0.5, delay=0.01)
    
    # Scan only a few common ports to avoid overwhelming the network
    results = scanner.scan('127.0.0.0/30', '80,443,22')
    
    # Group results by host
    hosts = {}
    for result in results:
        if result.host not in hosts:
            hosts[result.host] = []
        if result.status == 'open':
            hosts[result.host].append(result)
    
    # Display results
    for host, open_ports in hosts.items():
        if open_ports:
            print(f"\nHost {host}: {len(open_ports)} open port(s)")


def example_with_banner_analysis():
    """Example: Analyze service banners"""
    print("\n" + "=" * 80)
    print("Example 4: Banner Analysis")
    print("=" * 80)
    
    scanner = PortScanner(timeout=2.0)  # Longer timeout for banner grabbing
    results = scanner.scan('scanme.nmap.org', '22,80')
    
    for result in results:
        if result.status == 'open':
            print(f"\nPort {result.port} ({result.service}):")
            print(f"  Status: {result.status}")
            if result.banner:
                print(f"  Banner: {result.banner}")
                
                # Simple banner analysis
                if 'SSH' in result.banner:
                    print(f"  → SSH server detected")
                    if 'OpenSSH' in result.banner:
                        print(f"  → Running OpenSSH")
                elif 'HTTP' in result.banner:
                    print(f"  → HTTP server detected")


def example_custom_ports():
    """Example: Scan custom port list"""
    print("\n" + "=" * 80)
    print("Example 5: Custom Port List")
    print("=" * 80)
    
    # Top 20 most common ports
    common_ports = '21,22,23,25,53,80,110,143,443,445,3306,3389,5432,6379,8080,8443,27017'
    
    scanner = PortScanner(timeout=1.0, randomize=True)
    results = scanner.scan('scanme.nmap.org', common_ports)
    
    # Create summary
    summary = {
        'open': 0,
        'closed': 0,
        'filtered': 0
    }
    
    for result in results:
        summary[result.status] = summary.get(result.status, 0) + 1
    
    print(f"\nScan Summary:")
    print(f"  Open:     {summary['open']}")
    print(f"  Closed:   {summary['closed']}")
    print(f"  Filtered: {summary['filtered']}")


def example_programmatic_usage():
    """Example: Use scanner results programmatically"""
    print("\n" + "=" * 80)
    print("Example 6: Programmatic Usage")
    print("=" * 80)
    
    scanner = PortScanner(timeout=1.0)
    results = scanner.scan('scanme.nmap.org', '1-1000')
    
    # Find all web servers
    web_ports = [r for r in results if r.status == 'open' and r.port in [80, 443, 8080, 8443]]
    
    if web_ports:
        print(f"\nFound {len(web_ports)} web server(s):")
        for result in web_ports:
            protocol = 'HTTPS' if result.port in [443, 8443] else 'HTTP'
            print(f"  {protocol} on port {result.port}")
    
    # Find SSH servers
    ssh_ports = [r for r in results if r.status == 'open' and r.port == 22]
    
    if ssh_ports:
        print(f"\nFound SSH server:")
        for result in ssh_ports:
            if result.banner:
                print(f"  Version: {result.banner}")
    
    # Security check: Find potentially risky open ports
    risky_ports = [21, 23, 3389]  # FTP, Telnet, RDP
    risky_open = [r for r in results if r.status == 'open' and r.port in risky_ports]
    
    if risky_open:
        print(f"\n⚠️  Warning: Found {len(risky_open)} potentially risky open port(s):")
        for result in risky_open:
            print(f"  Port {result.port} ({result.service}) - Consider securing or disabling")


if __name__ == '__main__':
    print("\n[*] Port Scanner Examples\n")
    print("Note: These examples use scanme.nmap.org, a host specifically")
    print("set up for testing port scanners. Always get permission before")
    print("scanning other systems!\n")
    
    # Run examples
    # Uncomment the examples you want to run
    
    example_basic_scan()
    # example_range_scan()
    # example_subnet_scan()  # Use with caution!
    # example_with_banner_analysis()
    # example_custom_ports()
    # example_programmatic_usage()
    
    print("\n[+] Examples completed!\n")
