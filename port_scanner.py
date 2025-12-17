"""
Advanced Network Port Scanner
A concurrent port scanner with service detection and banner grabbing capabilities.
"""

import socket
import asyncio
import ipaddress
import random
import time
from typing import List, Tuple, Optional
from dataclasses import dataclass
from concurrent.futures import ThreadPoolExecutor
import argparse


@dataclass
class ScanResult:
    """Represents the result of scanning a single port"""
    host: str
    port: int
    status: str  # 'open', 'closed', 'filtered'
    service: Optional[str] = None
    banner: Optional[str] = None


class PortScanner:
    """Advanced port scanner with concurrent scanning and service detection"""
    
    # Common ports and their typical services
    COMMON_PORTS = {
        20: 'FTP-DATA', 21: 'FTP', 22: 'SSH', 23: 'Telnet',
        25: 'SMTP', 53: 'DNS', 80: 'HTTP', 110: 'POP3',
        143: 'IMAP', 443: 'HTTPS', 445: 'SMB', 3306: 'MySQL',
        3389: 'RDP', 5432: 'PostgreSQL', 6379: 'Redis',
        8080: 'HTTP-Proxy', 8443: 'HTTPS-Alt', 27017: 'MongoDB'
    }
    
    def __init__(self, timeout: float = 1.0, delay: float = 0.0, randomize: bool = True):
        """
        Initialize the port scanner
        
        Args:
            timeout: Socket connection timeout in seconds
            delay: Delay between scans to avoid rate limiting
            randomize: Whether to randomize port scanning order
        """
        self.timeout = timeout
        self.delay = delay
        self.randomize = randomize
    
    def parse_target(self, target: str) -> List[str]:
        """
        Parse target input (single host or CIDR subnet)
        
        Args:
            target: Host (e.g., 'scanme.nmap.org') or subnet (e.g., '192.168.1.0/24')
        
        Returns:
            List of IP addresses/hostnames to scan
        """
        try:
            # Try parsing as CIDR network
            network = ipaddress.ip_network(target, strict=False)
            # Limit subnet scans to avoid scanning too many hosts
            hosts = list(network.hosts())
            if len(hosts) > 256:
                print(f"Warning: Subnet contains {len(hosts)} hosts. Limiting to first 256.")
                hosts = hosts[:256]
            return [str(ip) for ip in hosts]
        except ValueError:
            # Not a valid CIDR, treat as single host
            return [target]
    
    def parse_ports(self, port_spec: str) -> List[int]:
        """
        Parse port specification
        
        Args:
            port_spec: Port specification (e.g., '80', '1-1000', '22,80,443')
        
        Returns:
            List of port numbers to scan
        """
        ports = []
        
        for part in port_spec.split(','):
            part = part.strip()
            if '-' in part:
                # Port range
                start, end = map(int, part.split('-'))
                ports.extend(range(start, end + 1))
            else:
                # Single port
                ports.append(int(part))
        
        return sorted(set(ports))  # Remove duplicates and sort
    
    def scan_port(self, host: str, port: int) -> ScanResult:
        """
        Scan a single port on a host
        
        Args:
            host: Target host
            port: Port number to scan
        
        Returns:
            ScanResult object with scan details
        """
        try:
            # Create socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            
            # Attempt connection
            result = sock.connect_ex((host, port))
            
            if result == 0:
                # Port is open, attempt banner grabbing
                service = self.COMMON_PORTS.get(port, 'Unknown')
                banner = self.grab_banner(sock, port)
                sock.close()
                
                return ScanResult(
                    host=host,
                    port=port,
                    status='open',
                    service=service,
                    banner=banner
                )
            else:
                sock.close()
                return ScanResult(host=host, port=port, status='closed')
                
        except socket.timeout:
            return ScanResult(host=host, port=port, status='filtered')
        except socket.error:
            return ScanResult(host=host, port=port, status='filtered')
        except Exception as e:
            return ScanResult(host=host, port=port, status='error')
    
    def grab_banner(self, sock: socket.socket, port: int) -> Optional[str]:
        """
        Attempt to grab service banner
        
        Args:
            sock: Connected socket
            port: Port number (used to determine protocol)
        
        Returns:
            Banner string if available, None otherwise
        """
        try:
            # For HTTP/HTTPS, send HTTP request
            if port in [80, 8080, 443, 8443]:
                sock.send(b'GET / HTTP/1.1\r\nHost: target\r\n\r\n')
            # For other services, just try to receive
            
            sock.settimeout(0.5)  # Short timeout for banner
            banner = sock.recv(1024).decode('utf-8', errors='ignore').strip()
            
            # Clean up banner (first line only, max 100 chars)
            if banner:
                banner = banner.split('\n')[0][:100]
                return banner
            
        except:
            pass
        
        return None
    
    def scan_host_concurrent(self, host: str, ports: List[int], max_workers: int = 100) -> List[ScanResult]:
        """
        Scan multiple ports on a host concurrently using threads
        
        Args:
            host: Target host
            ports: List of ports to scan
            max_workers: Maximum number of concurrent threads
        
        Returns:
            List of ScanResult objects
        """
        # Randomize port order if requested
        if self.randomize:
            ports = ports.copy()
            random.shuffle(ports)
        
        results = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all scan tasks
            futures = [executor.submit(self.scan_port, host, port) for port in ports]
            
            # Collect results as they complete
            for future in futures:
                result = future.result()
                results.append(result)
                
                # Add delay if configured
                if self.delay > 0:
                    time.sleep(self.delay)
        
        return results
    
    def scan(self, target: str, port_spec: str, max_workers: int = 100) -> List[ScanResult]:
        """
        Main scanning function
        
        Args:
            target: Target host or subnet
            port_spec: Port specification
            max_workers: Maximum concurrent workers
        
        Returns:
            List of all scan results
        """
        hosts = self.parse_target(target)
        ports = self.parse_ports(port_spec)
        
        print(f"[*] Scanning {len(hosts)} host(s) on {len(ports)} port(s)")
        print(f"[*] Timeout: {self.timeout}s | Delay: {self.delay}s | Randomize: {self.randomize}")
        print("-" * 80)
        
        all_results = []
        start_time = time.time()
        
        for host in hosts:
            print(f"\n[*] Scanning host: {host}")
            results = self.scan_host_concurrent(host, ports, max_workers)
            all_results.extend(results)
            
            # Display open ports for this host
            open_ports = [r for r in results if r.status == 'open']
            if open_ports:
                print(f"[+] Found {len(open_ports)} open port(s) on {host}")
                for result in open_ports:
                    banner_info = f" | Banner: {result.banner}" if result.banner else ""
                    print(f"    Port {result.port:5d} | {result.service:15s} | OPEN{banner_info}")
            else:
                print(f"[-] No open ports found on {host}")
        
        elapsed_time = time.time() - start_time
        
        print("\n" + "=" * 80)
        print(f"[*] Scan completed in {elapsed_time:.2f} seconds")
        print(f"[*] Total ports scanned: {len(all_results)}")
        print(f"[*] Open ports found: {len([r for r in all_results if r.status == 'open'])}")
        print("=" * 80)
        
        return all_results


def main():
    """Command-line interface for the port scanner"""
    parser = argparse.ArgumentParser(
        description='Advanced Network Port Scanner',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Scan common ports on a single host
  python port_scanner.py scanme.nmap.org -p 1-1000
  
  # Scan specific ports on a subnet
  python port_scanner.py 192.168.1.0/24 -p 22,80,443
  
  # Scan with delay to avoid rate limiting
  python port_scanner.py example.com -p 1-100 --delay 0.01
  
  # Scan top 20 common ports
  python port_scanner.py scanme.nmap.org -p 21,22,23,25,53,80,110,143,443,445,3306,3389,5432,6379,8080
        """
    )
    
    parser.add_argument('target', help='Target host or subnet (e.g., scanme.nmap.org or 192.168.1.0/24)')
    parser.add_argument('-p', '--ports', default='1-1000', help='Ports to scan (e.g., 80, 1-1000, 22,80,443)')
    parser.add_argument('-t', '--timeout', type=float, default=1.0, help='Connection timeout in seconds (default: 1.0)')
    parser.add_argument('-d', '--delay', type=float, default=0.0, help='Delay between scans in seconds (default: 0.0)')
    parser.add_argument('-w', '--workers', type=int, default=100, help='Maximum concurrent workers (default: 100)')
    parser.add_argument('--no-randomize', action='store_true', help='Disable port randomization')
    
    args = parser.parse_args()
    
    # Create scanner instance
    scanner = PortScanner(
        timeout=args.timeout,
        delay=args.delay,
        randomize=not args.no_randomize
    )
    
    # Run scan
    try:
        results = scanner.scan(args.target, args.ports, args.workers)
    except KeyboardInterrupt:
        print("\n[!] Scan interrupted by user")
    except Exception as e:
        print(f"[!] Error: {e}")


if __name__ == '__main__':
    main()
