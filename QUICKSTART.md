# Quick Start Guide

##  Fixed Issues

1. **Import Error Fixed**: Changed `from network-port-scanner.port_scanner` to `from port_scanner`
2. **Usage Clarified**: The scanner requires a target argument

## How to Use

### 1. Command-Line Usage

The scanner **requires** a target host. Here are the correct ways to run it:

```bash
# Basic scan - scan common ports on a host
python port_scanner.py scanme.nmap.org -p 22,80,443

# Scan a range of ports
python port_scanner.py scanme.nmap.org -p 1-1000

# Scan with custom timeout and delay
python port_scanner.py scanme.nmap.org -p 1-100 -t 0.5 -d 0.01

# Scan a subnet (use with permission!)
python port_scanner.py 192.168.1.0/24 -p 80,443

# Full options
python port_scanner.py TARGET -p PORTS -t TIMEOUT -d DELAY -w WORKERS
```

### 2. Programmatic Usage

Run the example script:

```bash
python example_usage.py
```

Or use in your own code:

```python
from port_scanner import PortScanner

# Create scanner
scanner = PortScanner(timeout=1.0, randomize=True)

# Scan ports
results = scanner.scan('scanme.nmap.org', '22,80,443')

# Process results
for result in results:
    if result.status == 'open':
        print(f"Port {result.port}: {result.service}")
        if result.banner:
            print(f"  Banner: {result.banner}")
```

## Common Examples

### Example 1: Quick Web Server Check
```bash
python port_scanner.py example.com -p 80,443,8080,8443
```

### Example 2: SSH and Database Ports
```bash
python port_scanner.py myserver.com -p 22,3306,5432,27017
```

### Example 3: Top 20 Common Ports
```bash
python port_scanner.py scanme.nmap.org -p 21,22,23,25,53,80,110,143,443,445,3306,3389,5432,6379,8080
```

### Example 4: Stealth Scan (with delays)
```bash
python port_scanner.py target.com -p 1-1000 -d 0.05 -t 0.5
```

### Example 5: Fast Scan (more workers, shorter timeout)
```bash
python port_scanner.py target.com -p 1-1000 -w 200 -t 0.3
```

## Understanding the Errors

### ❌ Error 1: "arguments are required: target"
```bash
python port_scanner.py
# ERROR: Missing target!
```

**Fix:** Always provide a target host
```bash
python port_scanner.py scanme.nmap.org -p 80
# ✅ Correct
```

### ❌ Error 2: "SyntaxError: invalid syntax" (import error)
```python
from network-port-scanner.port_scanner import PortScanner
# ERROR: Can't use hyphens in module names!
```

**Fix:** Use simple import (files are in same directory)
```python
from port_scanner import PortScanner
# ✅ Correct
```

## Command-Line Options Reference

| Option | Short | Description | Default | Example |
|--------|-------|-------------|---------|---------|
| target | - | Host or subnet to scan | *required* | `scanme.nmap.org` |
| --ports | -p | Ports to scan | `1-1000` | `-p 22,80,443` |
| --timeout | -t | Connection timeout (seconds) | `1.0` | `-t 0.5` |
| --delay | -d | Delay between scans (seconds) | `0.0` | `-d 0.01` |
| --workers | -w | Max concurrent threads | `100` | `-w 200` |
| --no-randomize | - | Disable port randomization | `False` | `--no-randomize` |
| --help | -h | Show help message | - | `-h` |

## Port Specification Formats

```bash
# Single port
-p 80

# Multiple ports (comma-separated)
-p 22,80,443

# Port range
-p 1-1000

# Combination
-p 1-100,443,8080,9000-9100
```

## Target Formats

```bash
# Domain name
python port_scanner.py example.com -p 80

# IP address
python port_scanner.py 192.168.1.1 -p 22,80

# Subnet (CIDR notation)
python port_scanner.py 192.168.1.0/24 -p 80,443
```

## Output Explanation

```
[*] Scanning 1 host(s) on 3 port(s)
[*] Timeout: 1.0s | Delay: 0.0s | Randomize: True
--------------------------------------------------------------------------------

[*] Scanning host: scanme.nmap.org
[+] Found 2 open port(s) on scanme.nmap.org
    Port    22 | SSH             | OPEN | Banner: SSH-2.0-OpenSSH_6.6.1p1
    Port    80 | HTTP            | OPEN | Banner: HTTP/1.1 200 OK

================================================================================
[*] Scan completed in 2.48 seconds
[*] Total ports scanned: 3
[*] Open ports found: 2
================================================================================
```

**Legend:**
- `[*]` = Information
- `[+]` = Success/Found
- `[-]` = Not found
- `[!]` = Warning/Error

## Performance Tips

### Faster Scanning
```bash
# Increase workers, decrease timeout
python port_scanner.py target.com -p 1-1000 -w 200 -t 0.3
```

### Avoid Rate Limiting
```bash
# Add delays, reduce workers
python port_scanner.py target.com -p 1-1000 -w 50 -d 0.05
```

### Stealth Mode
```bash
# Longer timeout, delays, fewer workers
python port_scanner.py target.com -p 1-100 -t 2 -d 0.1 -w 20
```

## Safety Reminders

⚠️ **IMPORTANT:**
- Only scan systems you own or have permission to scan
- `scanme.nmap.org` is specifically set up for testing
- Unauthorized scanning may be illegal
- Some networks may block aggressive scanning

## Troubleshooting

### Slow Scans?
- Decrease timeout: `-t 0.5`
- Increase workers: `-w 200`

### Getting Blocked?
- Add delays: `-d 0.05`
- Reduce workers: `-w 50`
- Increase timeout: `-t 2`

### No Open Ports Found?
- Firewall may be blocking
- Try increasing timeout: `-t 2`
- Verify target is reachable: `ping target.com`

## Next Steps

1. Try the examples above
2. Run `python example_usage.py` to see programmatic usage
3. Read `README.md` for detailed documentation

Happy scanning! 
