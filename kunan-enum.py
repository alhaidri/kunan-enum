
```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════════════╗
║                                                                          ║
║     ██╗  ██╗██╗   ██╗███╗   ██╗ █████╗ ███╗   ██╗    ████████╗          ║
║     ██║ ██╔╝██║   ██║████╗  ██║██╔══██╗████╗  ██║    ╚══██╔══╝          ║
║     █████╔╝ ██║   ██║██╔██╗ ██║███████║██╔██╗ ██║       ██║             ║
║     ██╔═██╗ ██║   ██║██║╚██╗██║██╔══██║██║╚██╗██║       ██║             ║
║     ██║  ██╗╚██████╔╝██║ ╚████║██║  ██║██║ ╚████║       ██║    ●        ║
║     ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝╚═╝  ╚═╝╚═╝  ╚═══╝       ╚═╝             ║
║                                                                          ║
║              🔍 ULTIMATE ENUMERATION SUITE v3.0 🔍                       ║
║                                                                          ║
║              "There is always only one truth!" - 真実はいつも一つ         ║
║                                                                          ║
╚══════════════════════════════════════════════════════════════════════════╝

Kunan T. - Ultimate Enumeration Tool
Automated Reconnaissance & Enumeration Framework
For authorized penetration testing only.

Author: Kunan T. Team
Version: 3.0
"""

import subprocess
import sys
import os
import re
import json
import socket
import ssl
import threading
import time
import argparse
import shutil
import signal
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlparse
import ipaddress
import struct

# ═══════════════════════════════════════════════════════════════
# الإعدادات العامة
# ═══════════════════════════════════════════════════════════════
VERSION = "3.0"
AUTHOR = "Kunan T. Team"
THREADS = 50
DEFAULT_TIMEOUT = 600

# Wordlists المفضلة
WORDLISTS = {
    'dirs_small': '/usr/share/wordlists/dirb/common.txt',
    'dirs_medium': '/usr/share/wordlists/dirbuster/directory-list-2.3-medium.txt',
    'dirs_large': '/usr/share/wordlists/dirbuster/directory-list-2.3-big.txt',
    'subdomains': '/usr/share/seclists/Discovery/DNS/subdomains-top1million-5000.txt',
    'users': '/usr/share/seclists/Usernames/top-usernames-shortlist.txt',
    'passwords': '/usr/share/wordlists/rockyou.txt',
}

# ═══════════════════════════════════════════════════════════════
# الألوان - مستوحاة من المحقق كونان
# ═══════════════════════════════════════════════════════════════
class C:
    """ألوان الطرفية"""
    NAVY = '\033[38;5;17m'
    BLUE = '\033[38;5;21m'
    DARK_BLUE = '\033[38;5;18m'
    RED = '\033[38;5;160m'
    CRIMSON = '\033[38;5;124m'
    WHITE = '\033[38;5;255m'
    GRAY = '\033[38;5;245m'
    DARK = '\033[38;5;238m'
    SILVER = '\033[38;5;250m'
    GREEN = '\033[38;5;34m'
    YELLOW = '\033[38;5;214m'
    ORANGE = '\033[38;5;208m'
    CYAN = '\033[38;5;39m'
    MAGENTA = '\033[38;5;199m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'
    RESET = '\033[0m'

def print_success(msg):
    print(f"{C.GREEN}[✓]{C.END} {msg}")

def print_error(msg):
    print(f"{C.RED}[✗]{C.END} {msg}")

def print_info(msg):
    print(f"{C.CYAN}[*]{C.END} {msg}")

def print_warning(msg):
    print(f"{C.YELLOW}[!]{C.END} {msg}")

def print_found(msg):
    print(f"{C.RED}[+]{C.END} {C.WHITE}{msg}{C.END}")

def print_status(msg):
    print(f"{C.DARK}[~]{C.END} {C.GRAY}{msg}{C.END}")

def print_section(title):
    width = 74
    print(f"\n{C.NAVY}╔{'═' * (width-2)}╗{C.END}")
    print(f"{C.NAVY}║{C.END}{C.WHITE}{title.center(width-2)}{C.NAVY}║{C.END}")
    print(f"{C.NAVY}╚{'═' * (width-2)}╝{C.END}\n")

# ═══════════════════════════════════════════════════════════════
# فحص الأدوات
# ═══════════════════════════════════════════════════════════════
def check_tool(tool):
    return shutil.which(tool) is not None

def check_all_tools():
    tools = {
        'required': ['nmap'],
        'recommended': [
            'gobuster', 'dirb', 'nikto', 'whatweb', 'wpscan',
            'sslscan', 'testssl.sh',
            'enum4linux', 'smbclient', 'smbmap', 'crackmapexec',
            'dig', 'dnsenum', 'dnsrecon', 'sublist3r',
            'ldapsearch',
            'snmpwalk', 'snmp-check', 'onesixtyone',
            'hydra', 'medusa',
            'searchsploit',
            'nuclei',
            'ffuf', 'feroxbuster',
            'curl', 'wget',
            'wafw00f', 'nmap', 'hping3', 'iptables'
        ]
    }
    
    print_info("Checking required tools...")
    
    missing_required = [t for t in tools['required'] if not check_tool(t)]
    missing_recommended = [t for t in tools['recommended'] if not check_tool(t)]
    
    if missing_required:
        print_error(f"Missing required: {', '.join(missing_required)}")
        print_info(f"Install: sudo apt install {' '.join(missing_required)}")
        sys.exit(1)
    
    print_success("All required tools installed")
    
    if missing_recommended:
        print_warning(f"Missing recommended: {', '.join(missing_recommended[:5])}...")
        print_status("Some features may not work")
    
    return True

def find_wordlist(wordlist_type='dirs_small'):
    paths = [
        WORDLISTS.get(wordlist_type),
        '/usr/share/wordlists/dirb/common.txt',
        '/usr/share/wordlists/dirbuster/directory-list-2.3-small.txt',
        '/usr/share/seclists/Discovery/Web-Content/common.txt',
        '/usr/share/seclists/Discovery/Web-Content/directory-list-2.3-small.txt',
    ]
    
    for path in paths:
        if path and os.path.exists(path):
            return path
    
    return None

# ═══════════════════════════════════════════════════════════════
# تنفيذ الأوامر
# ═══════════════════════════════════════════════════════════════
def run_command(cmd, timeout=DEFAULT_TIMEOUT, verbose=False):
    try:
        if verbose:
            print_status(f"Running: {cmd[:80]}...")
        
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        return result.stdout + result.stderr
    except subprocess.TimeoutExpired:
        return "[TIMEOUT] Command took too long"
    except Exception as e:
        return f"[ERROR] {str(e)}"

def run_command_live(cmd, timeout=DEFAULT_TIMEOUT):
    try:
        process = subprocess.Popen(
            cmd,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )
        
        output_lines = []
        start_time = time.time()
        
        for line in iter(process.stdout.readline, ''):
            if time.time() - start_time > timeout:
                process.kill()
                output_lines.append("[TIMEOUT]")
                break
            
            print(f"  {C.DARK}{line.rstrip()}{C.END}")
            output_lines.append(line)
        
        process.wait()
        return ''.join(output_lines)
        
    except Exception as e:
        return f"[ERROR] {str(e)}"

# ═══════════════════════════════════════════════════════════════
# مدير النتائج
# ═══════════════════════════════════════════════════════════════
class ResultsManager:
    def __init__(self, target, output_dir="kunan_enum"):
        self.target = target
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        safe_target = re.sub(r'[^\w\-.]', '_', str(target))
        self.base_dir = os.path.join(output_dir, f"{safe_target}_{self.timestamp}")
        
        self.dirs = {
            'root': self.base_dir,
            'nmap': os.path.join(self.base_dir, '01_nmap'),
            'web': os.path.join(self.base_dir, '02_web'),
            'smb': os.path.join(self.base_dir, '03_smb'),
            'dns': os.path.join(self.base_dir, '04_dns'),
            'ldap': os.path.join(self.base_dir, '05_ldap'),
            'snmp': os.path.join(self.base_dir, '06_snmp'),
            'services': os.path.join(self.base_dir, '07_services'),
            'vulns': os.path.join(self.base_dir, '08_vulnerabilities'),
            'loot': os.path.join(self.base_dir, '09_loot'),
            'exploits': os.path.join(self.base_dir, '10_exploits'),
            'firewall': os.path.join(self.base_dir, '11_firewall'),
        }
        
        for directory in self.dirs.values():
            os.makedirs(directory, exist_ok=True)
        
        self.log_file = os.path.join(self.base_dir, 'enumeration.log')
        self.report_file = os.path.join(self.base_dir, 'REPORT.md')
        self.json_file = os.path.join(self.base_dir, 'results.json')
        
        self.data = {
            'target': target,
            'start_time': datetime.now().isoformat(),
            'end_time': None,
            'os_info': None,
            'firewall': {
                'detected': False,
                'type': None,
                'vendor': None,
                'bypass_techniques': [],
                'bypass_results': []
            },
            'ports': {
                'tcp': [],
                'udp': []
            },
            'services': {},
            'web_apps': [],
            'dns': {
                'records': {},
                'subdomains': []
            },
            'smb': {
                'shares': [],
                'users': []
            },
            'credentials': [],
            'vulnerabilities': [],
            'findings': [],
            'recommendations': []
        }
        
        self._init_log()
        self._init_report()
    
    def _init_log(self):
        with open(self.log_file, 'w') as f:
            f.write(f"=" * 70 + "\n")
            f.write(f"Kunan T. Enumeration Log\n")
            f.write(f"Target: {self.target}\n")
            f.write(f"Started: {datetime.now()}\n")
            f.write(f"=" * 70 + "\n\n")
    
    def _init_report(self):
        with open(self.report_file, 'w') as f:
            f.write(f"""# 🔍 Kunan T. Enumeration Report

## Target Information

| Property | Value |
|----------|-------|
| **Target** | `{self.target}` |
| **Date** | {datetime.now().strftime("%Y-%m-%d %H:%M:%S")} |
| **Output** | `{self.base_dir}` |

---

""")
    
    def log(self, message, level="INFO"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        entry = f"[{timestamp}] [{level:8}] {message}"
        
        with open(self.log_file, 'a') as f:
            f.write(entry + "\n")
        
        if level == "SUCCESS":
            print_success(message)
        elif level == "ERROR":
            print_error(message)
        elif level == "WARNING":
            print_warning(message)
        elif level == "FOUND":
            print_found(message)
        elif level == "STATUS":
            print_status(message)
        else:
            print_info(message)
    
    def save_file(self, filename, content, subdir='root'):
        directory = self.dirs.get(subdir, self.base_dir)
        filepath = os.path.join(directory, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return filepath
    
    def append_report(self, section_title, content):
        with open(self.report_file, 'a') as f:
            f.write(f"\n## {section_title}\n\n")
            f.write(content)
            f.write("\n")
    
    def add_port(self, port, protocol='tcp', service='unknown', version='', state='open'):
        port_info = {
            'port': port,
            'protocol': protocol,
            'service': service,
            'version': version,
            'state': state
        }
        
        if protocol == 'tcp':
            if port not in [p['port'] for p in self.data['ports']['tcp']]:
                self.data['ports']['tcp'].append(port_info)
        else:
            if port not in [p['port'] for p in self.data['ports']['udp']]:
                self.data['ports']['udp'].append(port_info)
    
    def add_service(self, port, service_info):
        self.data['services'][str(port)] = service_info
    
    def add_vulnerability(self, name, severity='medium', description='', source='', port=None):
        vuln = {
            'name': name,
            'severity': severity,
            'description': description,
            'source': source,
            'port': port,
            'timestamp': datetime.now().isoformat()
        }
        
        if name not in [v['name'] for v in self.data['vulnerabilities']]:
            self.data['vulnerabilities'].append(vuln)
            return True
        return False
    
    def add_finding(self, category, title, description, severity='info'):
        finding = {
            'category': category,
            'title': title,
            'description': description,
            'severity': severity,
            'timestamp': datetime.now().isoformat()
        }
        self.data['findings'].append(finding)
    
    def add_credential(self, username, password, service, port=None):
        cred = {
            'username': username,
            'password': password,
            'service': service,
            'port': port
        }
        self.data['credentials'].append(cred)
        self.log(f"Credential found: {username}:{password} @ {service}", "FOUND")
    
    def get_open_ports(self, protocol='tcp'):
        return [p['port'] for p in self.data['ports'].get(protocol, [])]
    
    def finalize(self):
        self.data['end_time'] = datetime.now().isoformat()
        
        with open(self.json_file, 'w') as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)
        
        self._add_summary_to_report()
        
        return self.base_dir
    
    def _add_summary_to_report(self):
        tcp_ports = len(self.data['ports']['tcp'])
        udp_ports = len(self.data['ports']['udp'])
        vulns = len(self.data['vulnerabilities'])
        findings = len(self.data['findings'])
        creds = len(self.data['credentials'])
        
        vuln_by_sev = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0, 'info': 0}
        for v in self.data['vulnerabilities']:
            sev = v.get('severity', 'info').lower()
            vuln_by_sev[sev] = vuln_by_sev.get(sev, 0) + 1
        
        fw_detected = self.data['firewall'].get('detected', False)
        fw_type = self.data['firewall'].get('type', 'Unknown')
        
        summary = f"""
---

## 📊 Summary

### Statistics

| Metric | Count |
|--------|-------|
| TCP Ports | {tcp_ports} |
| UDP Ports | {udp_ports} |
| Services | {len(self.data['services'])} |
| Vulnerabilities | {vulns} |
| Findings | {findings} |
| Credentials | {creds} |
| Firewall Detected | {'✅ Yes - ' + str(fw_type) if fw_detected else '❌ No'} |

### Vulnerabilities by Severity

| Severity | Count |
|----------|-------|
| 🔴 Critical | {vuln_by_sev['critical']} |
| 🟠 High | {vuln_by_sev['high']} |
| 🟡 Medium | {vuln_by_sev['medium']} |
| 🔵 Low | {vuln_by_sev['low']} |
| ⚪ Info | {vuln_by_sev['info']} |

### Open Ports

**TCP:** {', '.join(map(str, self.get_open_ports('tcp')[:20]))}{'...' if tcp_ports > 20 else ''}

**UDP:** {', '.join(map(str, self.get_open_ports('udp')[:10]))}{'...' if udp_ports > 10 else ''}

---

*Report generated by Kunan T. Enumeration Suite v{VERSION}*

*"There is always only one truth!"*
"""
        
        with open(self.report_file, 'a') as f:
            f.write(summary)


# ═══════════════════════════════════════════════════════════════
# FIREWALL DETECTOR & BYPASS
# ═══════════════════════════════════════════════════════════════
class FirewallDetector:
    """كشف جدران الحماية وتقنيات التجاوز"""
    
    # توقيعات جدران الحماية المعروفة
    WAF_SIGNATURES = {
        'Cloudflare': [
            'cloudflare', 'cf-ray', '__cfduid', 'cf-request-id',
            'cloudflare-nginx', 'cf_chl_', 'attention required'
        ],
        'AWS WAF': [
            'awselb', 'aws-waf', 'x-amzn-requestid', 'x-amz-cf-id',
            'awsalb', 'x-amzn-trace-id'
        ],
        'Akamai': [
            'akamai', 'akamaighost', 'x-check-cacheable', 'x-akamai',
            'akamai ghost', 'ak_bmsc'
        ],
        'Imperva/Incapsula': [
            'incapsula', 'x-iinfo', 'x-cdn', 'visid_incap',
            'nlbi_', 'incap_ses'
        ],
        'F5 BIG-IP ASM': [
            'bigip', 'f5', 'ts', 'x-wa-info', 'f5-ltm',
            'x-cnection', 'set-cookie: ts'
        ],
        'ModSecurity': [
            'mod_security', 'modsecurity', 'mod_sec',
            'not acceptable', 'you don\'t have permission'
        ],
        'Barracuda': [
            'barracuda', 'barra_counter_session', 'bni__csrf'
        ],
        'Fortinet': [
            'fortigate', 'fortiweb', 'fortigate', 'fortibalancer'
        ],
        'Palo Alto': [
            'palo alto', 'pan-os', 'x-pan-os'
        ],
        'SonicWall': [
            'sonicwall', 'x-sonicwall', 'sonic wall'
        ],
        'Check Point': [
            'check point', 'cpfw', 'checkpoint'
        ],
        'Sucuri': [
            'sucuri', 'x-sucuri-id', 'x-sucuri-cache'
        ],
        'Wordfence': [
            'wordfence', 'generated by wordfence'
        ],
        'Nginx WAF': [
            'nginx', 'naxsi', 'x-denied-reason'
        ],
        'Generic WAF': [
            'web application firewall', 'waf', 'access denied',
            'forbidden', 'security violation', 'blocked'
        ]
    }
    
    # تقنيات التجاوز
    BYPASS_TECHNIQUES = {
        'ip_fragmentation': 'IP Fragmentation',
        'decoy_scan': 'Decoy Scanning',
        'source_port': 'Source Port Manipulation',
        'timing': 'Timing Evasion',
        'packet_fragmentation': 'Packet Fragmentation',
        'idle_scan': 'Idle/Zombie Scan',
        'http_header': 'HTTP Header Manipulation',
        'encoding': 'URL Encoding Bypass',
        'case_variation': 'Case Variation',
        'comment_insertion': 'Comment Insertion',
        'chunked_encoding': 'Chunked Encoding',
        'null_byte': 'Null Byte Injection',
        'protocol_bypass': 'Protocol-level Bypass',
        'ttl_manipulation': 'TTL Manipulation',
        'data_fragmentation': 'Data Fragmentation'
    }
    
    def __init__(self, results_manager):
        self.rm = results_manager
        self.target = results_manager.target
        self.firewall_info = {
            'detected': False,
            'type': None,
            'vendor': None,
            'confidence': 0,
            'evidence': [],
            'bypass_techniques': [],
            'bypass_results': [],
            'open_ports_after_bypass': []
        }
    
    def run_all(self):
        """تشغيل جميع فحوصات جدار الحماية"""
        print_section("FIREWALL DETECTION & BYPASS")
        
        # ═══════════════════════════════════════════════════════
        # 1. كشف WAF بالأدوات
        # ═══════════════════════════════════════════════════════
        self._detect_with_wafw00f()
        self._detect_with_nmap_scripts()
        
        # ═══════════════════════════════════════════════════════
        # 2. الكشف اليدوي بالتوقيعات
        # ═══════════════════════════════════════════════════════
        self._detect_by_http_response()
        self._detect_by_behavior()
        self._detect_network_firewall()
        
        # ═══════════════════════════════════════════════════════
        # 3. تقنيات التجاوز
        # ═══════════════════════════════════════════════════════
        if self.firewall_info['detected']:
            print_warning(f"Firewall detected: {self.firewall_info['vendor']} - Starting bypass techniques...")
            self._bypass_firewall()
        else:
            print_info("No obvious firewall detected. Running evasion techniques as precaution...")
            self._bypass_firewall()
        
        # ═══════════════════════════════════════════════════════
        # 4. حفظ النتائج
        # ═══════════════════════════════════════════════════════
        self.rm.data['firewall'] = self.firewall_info
        self._generate_report()
        
        return self.firewall_info
    
    def _detect_with_wafw00f(self):
        """كشف WAF باستخدام wafw00f"""
        if not check_tool('wafw00f'):
            print_status("wafw00f not installed. Install: pip3 install wafw00f")
            return
        
        print_info("Running wafw00f WAF detection...")
        
        # فحص HTTP و HTTPS
        for scheme in ['http', 'https']:
            url = f"{scheme}://{self.target}"
            output = run_command(f"wafw00f {url} -a 2>/dev/null", timeout=60)
            
            if output and 'No WAF' not in output and 'Error' not in output:
                self.rm.save_file(f"wafw00f_{scheme}.txt", output, "firewall")
                
                # استخراج نتائج wafw00f
                waf_match = re.search(r'is behind (.+?)$', output, re.MULTILINE | re.IGNORECASE)
                if waf_match:
                    vendor = waf_match.group(1).strip()
                    self.firewall_info['detected'] = True
                    self.firewall_info['vendor'] = vendor
                    self.firewall_info['type'] = 'WAF'
                    self.firewall_info['evidence'].append(f"wafw00f detected: {vendor}")
                    self.rm.log(f"WAF Detected: {vendor}", "FOUND")
                
                # فحص متعدد WAF
                multi_match = re.findall(r'The site (.+?) seems to be', output, re.IGNORECASE)
                if multi_match:
                    for m in multi_match:
                        self.firewall_info['evidence'].append(f"Possible WAF: {m}")
    
    def _detect_with_nmap_scripts(self):
        """كشف جدار الحماية باستخدام nmap scripts"""
        print_info("Detecting firewall with Nmap scripts...")
        
        # فحص ACK scan للكشف عن جدار الحماية
        output_ack = run_command(
            f"nmap -Pn -sA -p80,443,22,21,25,8080 {self.target} 2>/dev/null",
            timeout=120
        )
        self.rm.save_file("nmap_ack_scan.txt", output_ack, "firewall")
        
        # تحليل نتائج ACK scan
        filtered_ports = re.findall(r'(\d+)/tcp\s+filtered', output_ack)
        unfiltered_ports = re.findall(r'(\d+)/tcp\s+unfiltered', output_ack)
        
        if filtered_ports:
            self.firewall_info['detected'] = True
            self.firewall_info['evidence'].append(f"Filtered ports detected: {', '.join(filtered_ports)}")
            print_found(f"Filtered ports (firewall evidence): {', '.join(filtered_ports)}")
        
        # نمط الفحص بـ Window scan
        output_window = run_command(
            f"nmap -Pn -sW -p80,443,22,21,25,8080 {self.target} 2>/dev/null",
            timeout=120
        )
        self.rm.save_file("nmap_window_scan.txt", output_window, "firewall")
        
        # فحص firewall scripts
        output_scripts = run_command(
            f"nmap -Pn --script=firewall-bypass,firewalk -p80,443 {self.target} 2>/dev/null",
            timeout=180
        )
        self.rm.save_file("nmap_firewall_scripts.txt", output_scripts, "firewall")
        
        if 'bypass' in output_scripts.lower() or 'firewall' in output_scripts.lower():
            self.firewall_info['evidence'].append("Nmap firewall scripts found indicators")
    
    def _detect_by_http_response(self):
        """كشف WAF من خلال استجابات HTTP"""
        print_info("Detecting WAF by HTTP response analysis...")
        
        # إرسال طلبات HTTP مع payloads مشبوهة
        test_payloads = [
            # SQL Injection
            "/?id=1' OR '1'='1",
            # XSS
            "/?q=<script>alert(1)</script>",
            # Path Traversal
            "/?file=../../../../etc/passwd",
            # Command Injection  
            "/?cmd=;ls;",
            # Normal request للمقارنة
            "/"
        ]
        
        responses = []
        
        for payload in test_payloads:
            url = f"http://{self.target}{payload}"
            output = run_command(
                f"curl -s -I -k -L --max-time 10 "
                f"-H 'User-Agent: Mozilla/5.0' '{url}' 2>/dev/null",
                timeout=30
            )
            
            if output:
                responses.append({
                    'payload': payload,
                    'response': output
                })
                
                # فحص التوقيعات
                output_lower = output.lower()
                for vendor, signatures in self.WAF_SIGNATURES.items():
                    matches = [sig for sig in signatures if sig.lower() in output_lower]
                    if matches:
                        self.firewall_info['detected'] = True
                        if not self.firewall_info['vendor']:
                            self.firewall_info['vendor'] = vendor
                        self.firewall_info['confidence'] = min(100, self.firewall_info['confidence'] + 20)
                        self.firewall_info['evidence'].append(f"Signature match: {vendor} ({', '.join(matches[:2])})")
                        print_found(f"WAF Signature: {vendor} - {matches[0]}")
                
                # فحص رمز الاستجابة
                status_match = re.search(r'HTTP/\d+\.?\d*\s+(\d+)', output)
                if status_match:
                    status = int(status_match.group(1))
                    if status in [403, 406, 419, 429, 503] and payload != "/":
                        self.firewall_info['detected'] = True
                        self.firewall_info['evidence'].append(f"Blocking status code {status} for payload: {payload[:30]}")
        
        # حفظ نتائج التحليل
        analysis = json.dumps(responses, indent=2, default=str)
        self.rm.save_file("http_response_analysis.txt", analysis, "firewall")
    
    def _detect_by_behavior(self):
        """كشف جدار الحماية من خلال السلوك"""
        print_info("Detecting firewall by behavioral analysis...")
        
        behavioral_evidence = []
        
        # 1. فحص TTL
        ttl_output = run_command(f"ping -c 3 -W 2 {self.target} 2>/dev/null", timeout=15)
        ttl_match = re.search(r'ttl=(\d+)', ttl_output, re.IGNORECASE)
        if ttl_match:
            ttl = int(ttl_match.group(1))
            # TTL patterns
            if ttl <= 64:
                os_guess = "Linux/Unix"
            elif ttl <= 128:
                os_guess = "Windows"
            else:
                os_guess = "Network Device/Firewall"
                self.firewall_info['evidence'].append(f"High TTL ({ttl}) suggests network device")
                behavioral_evidence.append(f"TTL: {ttl} → {os_guess}")
        
        # 2. فحص TCP RST behavior
        rst_output = run_command(
            f"nmap -Pn -sS -p1,2,3,4,5 {self.target} 2>/dev/null",
            timeout=30
        )
        
        if 'filtered' in rst_output:
            behavioral_evidence.append("Non-standard ports are filtered (firewall behavior)")
            self.firewall_info['detected'] = True
        
        # 3. فحص ICMP behavior
        icmp_output = run_command(
            f"nmap -Pn --script=icmp-vuln {self.target} 2>/dev/null",
            timeout=30
        )
        
        # 4. Rate limiting detection
        print_status("Testing rate limiting...")
        rate_limit_detected = False
        
        for i in range(5):
            result = run_command(
                f"curl -s -o /dev/null -w '%{{http_code}}' -k --max-time 5 "
                f"http://{self.target}/ 2>/dev/null",
                timeout=10
            )
            if result.strip() == '429':
                rate_limit_detected = True
                break
        
        if rate_limit_detected:
            self.firewall_info['detected'] = True
            behavioral_evidence.append("Rate limiting detected (429 responses)")
            self.firewall_info['evidence'].append("Rate limiting active")
        
        if behavioral_evidence:
            self.rm.save_file("behavioral_analysis.txt", '\n'.join(behavioral_evidence), "firewall")
    
    def _detect_network_firewall(self):
        """كشف جدار الحماية على مستوى الشبكة"""
        print_info("Detecting network-level firewall...")
        
        network_evidence = []
        
        # 1. Traceroute للكشف عن الأجهزة الوسيطة
        trace_output = run_command(
            f"traceroute -T -p 80 {self.target} 2>/dev/null || "
            f"traceroute {self.target} 2>/dev/null",
            timeout=60
        )
        self.rm.save_file("traceroute.txt", trace_output, "firewall")
        
        # تحليل Traceroute
        hops = re.findall(r'^\s*(\d+)\s+', trace_output, re.MULTILINE)
        if hops:
            network_evidence.append(f"Network hops: {max([int(h) for h in hops])}")
            
            # كشف الـ hop الذي يحجب
            stars = re.findall(r'\*\s+\*\s+\*', trace_output)
            if stars:
                network_evidence.append(f"Detected {len(stars)} blocking hops in traceroute")
                self.firewall_info['detected'] = True
                self.firewall_info['evidence'].append(f"Traceroute shows {len(stars)} blocking hops")
        
        # 2. hping3 للكشف عن stateful firewall
        if check_tool('hping3'):
            hping_output = run_command(
                f"hping3 -S -p 80 -c 3 {self.target} 2>/dev/null",
                timeout=30
            )
            self.rm.save_file("hping3_test.txt", hping_output, "firewall")
            
            if 'flags=RA' in hping_output or 'flags=R' in hping_output:
                network_evidence.append("RST responses indicate possible stateful filtering")
            
            if 'timeout' in hping_output.lower():
                self.firewall_info['detected'] = True
                network_evidence.append("Packet drops detected with hping3")
        
        # 3. فحص ICMP unreachable
        icmp_check = run_command(
            f"nmap -Pn -sU -p161 --host-timeout 10s {self.target} 2>/dev/null",
            timeout=30
        )
        
        if 'admin-prohibited' in icmp_check.lower():
            self.firewall_info['detected'] = True
            network_evidence.append("ICMP admin-prohibited messages (firewall blocking)")
        
        if network_evidence:
            report_content = "\n".join(network_evidence)
            self.rm.save_file("network_firewall_analysis.txt", report_content, "firewall")
            
            for evidence in network_evidence:
                self.firewall_info['evidence'].append(evidence)
    
    def _bypass_firewall(self):
        """تطبيق تقنيات تجاوز جدار الحماية"""
        print_section("FIREWALL BYPASS TECHNIQUES")
        
        bypass_results = []
        
        # ═══════════════════════════════════════════════════════
        # 1. Nmap Evasion Techniques
        # ═══════════════════════════════════════════════════════
        print_info("[1/8] Nmap Evasion Scanning...")
        nmap_bypass_results = self._nmap_evasion_scan()
        bypass_results.extend(nmap_bypass_results)
        
        # ═══════════════════════════════════════════════════════
        # 2. Decoy Scanning
        # ═══════════════════════════════════════════════════════
        print_info("[2/8] Decoy Scanning...")
        decoy_results = self._decoy_scan()
        bypass_results.extend(decoy_results)
        
        # ═══════════════════════════════════════════════════════
        # 3. Source Port Manipulation
        # ═══════════════════════════════════════════════════════
        print_info("[3/8] Source Port Manipulation...")
        sport_results = self._source_port_bypass()
        bypass_results.extend(sport_results)
        
        # ═══════════════════════════════════════════════════════
        # 4. Packet Fragmentation
        # ═══════════════════════════════════════════════════════
        print_info("[4/8] Packet Fragmentation...")
        frag_results = self._packet_fragmentation()
        bypass_results.extend(frag_results)
        
        # ═══════════════════════════════════════════════════════
        # 5. Idle/Zombie Scan
        # ═══════════════════════════════════════════════════════
        print_info("[5/8] Idle Scan (finding zombie hosts)...")
        idle_results = self._idle_scan()
        bypass_results.extend(idle_results)
        
        # ═══════════════════════════════════════════════════════
        # 6. HTTP Header Manipulation (WAF Bypass)
        # ═══════════════════════════════════════════════════════
        print_info("[6/8] HTTP Header Manipulation...")
        http_results = self._http_header_bypass()
        bypass_results.extend(http_results)
        
        # ═══════════════════════════════════════════════════════
        # 7. Timing Evasion
        # ═══════════════════════════════════════════════════════
        print_info("[7/8] Timing Evasion...")
        timing_results = self._timing_evasion()
        bypass_results.extend(timing_results)
        
        # ═══════════════════════════════════════════════════════
        # 8. Protocol-level Bypass
        # ═══════════════════════════════════════════════════════
        print_info("[8/8] Protocol-level Bypass...")
        protocol_results = self._protocol_bypass()
        bypass_results.extend(protocol_results)
        
        # حفظ نتائج التجاوز
        self.firewall_info['bypass_results'] = bypass_results
        
        # تحليل النتائج
        successful = [r for r in bypass_results if r.get('success', False)]
        
        print(f"\n{C.WHITE}{'─' * 60}{C.END}")
        print(f"{C.WHITE}Bypass Results Summary:{C.END}")
        print(f"  Total techniques tried: {len(bypass_results)}")
        print(f"  {C.GREEN}Successful: {len(successful)}{C.END}")
        print(f"  {C.RED}Failed: {len(bypass_results) - len(successful)}{C.END}")
        
        if successful:
            print(f"\n{C.GREEN}[✓] Successful bypass techniques:{C.END}")
            for result in successful:
                print(f"  → {result['technique']}: {result.get('detail', '')}")
                self.firewall_info['bypass_techniques'].append(result['technique'])
        
        # حفظ التقرير الكامل
        bypass_report = json.dumps(bypass_results, indent=2, default=str)
        self.rm.save_file("bypass_results.json", bypass_report, "firewall")
    
    def _nmap_evasion_scan(self):
        """فحص nmap مع تقنيات التهرب"""
        results = []
        
        # التقنية 1: MTU Manipulation
        mtu_output = run_command(
            f"nmap -Pn -sS -p80,443,22,8080 --mtu 8 {self.target} 2>/dev/null",
            timeout=120
        )
        self.rm.save_file("bypass_mtu.txt", mtu_output, "firewall")
        
        open_ports = re.findall(r'(\d+)/tcp\s+open', mtu_output)
        results.append({
            'technique': 'MTU Manipulation (--mtu 8)',
            'success': len(open_ports) > 0,
            'detail': f"Found ports: {', '.join(open_ports)}" if open_ports else "No ports found",
            'ports': open_ports
        })
        
        if open_ports:
            print_found(f"MTU bypass - Open ports: {', '.join(open_ports)}")
        
        # التقنية 2: Bad Checksum
        bad_checksum = run_command(
            f"nmap -Pn --badsum -p80,443,22 {self.target} 2>/dev/null",
            timeout=60
        )
        self.rm.save_file("bypass_badchecksum.txt", bad_checksum, "firewall")
        
        # تحليل - إذا ردّ الهدف على الحزم الخاطئة فهو لا يفحص checksum
        checksum_open = re.findall(r'(\d+)/tcp\s+open', bad_checksum)
        results.append({
            'technique': 'Bad Checksum (--badsum)',
            'success': len(checksum_open) > 0,
            'detail': f"Target responds to bad checksums!" if checksum_open else "No response",
            'ports': checksum_open
        })
        
        # التقنية 3: Data Length Padding
        data_length = run_command(
            f"nmap -Pn --data-length 25 -p80,443,22,8080 {self.target} 2>/dev/null",
            timeout=120
        )
        self.rm.save_file("bypass_datalength.txt", data_length, "firewall")
        
        dl_open = re.findall(r'(\d+)/tcp\s+open', data_length)
        results.append({
            'technique': 'Data Length Padding (--data-length 25)',
            'success': len(dl_open) > 0,
            'detail': f"Found ports: {', '.join(dl_open)}" if dl_open else "No ports found",
            'ports': dl_open
        })
        
        # تحديث المنافذ المكتشفة عبر التجاوز
        all_bypass_ports = []
        for r in results:
            all_bypass_ports.extend(r.get('ports', []))
        
        if all_bypass_ports:
            self.firewall_info['open_ports_after_bypass'].extend(
                [int(p) for p in set(all_bypass_ports)]
            )
        
        return results
    
    def _decoy_scan(self):
        """فحص Decoy - إخفاء IP الحقيقي"""
        results = []
        
        # إنشاء قائمة IPs وهمية
        decoy_ips = [
            "10.0.0.1,10.0.0.2,10.0.0.3,ME",  # IPs محلية + IP الحقيقي
            "192.168.1.1,192.168.1.2,ME,192.168.1.100",
            "RND:5,ME"  # 5 IPs عشوائية + IP الحقيقي
        ]
        
        for decoys in decoy_ips:
            output = run_command(
                f"nmap -Pn -sS -D {decoys} -p80,443,22,8080,21 {self.target} 2>/dev/null",
                timeout=120
            )
            
            decoy_label = decoys[:20]
            self.rm.save_file(f"bypass_decoy_{decoy_label.replace(',','_')}.txt", output, "firewall")
            
            open_ports = re.findall(r'(\d+)/tcp\s+open', output)
            
            results.append({
                'technique': f'Decoy Scan ({decoy_label})',
                'success': len(open_ports) > 0,
                'detail': f"Found ports with decoys: {', '.join(open_ports)}" if open_ports else "No additional ports",
                'ports': open_ports
            })
            
            if open_ports:
                print_found(f"Decoy scan revealed ports: {', '.join(open_ports)}")
        
        return results
    
    def _source_port_bypass(self):
        """تجاوز باستخدام منافذ مصدر محددة"""
        results = []
        
        # منافذ المصدر الشائع التي تتجاوز الجدران
        trusted_ports = [
            (53, "DNS"),      # DNS
            (67, "DHCP"),     # DHCP
            (80, "HTTP"),     # HTTP
            (443, "HTTPS"),   # HTTPS
            (20, "FTP-DATA"), # FTP Data
            (88, "Kerberos"), # Kerberos
            (123, "NTP"),     # NTP
        ]
        
        for sport, sport_name in trusted_ports:
            output = run_command(
                f"nmap -Pn -sS -g {sport} -p80,443,22,8080,21,25 {self.target} 2>/dev/null",
                timeout=120
            )
            
            self.rm.save_file(f"bypass_sport_{sport}.txt", output, "firewall")
            
            open_ports = re.findall(r'(\d+)/tcp\s+open', output)
            
            results.append({
                'technique': f'Source Port {sport} ({sport_name})',
                'success': len(open_ports) > 0,
                'detail': f"Ports found using source port {sport}: {', '.join(open_ports)}" if open_ports else f"No bypass via port {sport}",
                'ports': open_ports
            })
            
            if open_ports:
                print_found(f"Source port {sport} bypass - Found: {', '.join(open_ports)}")
        
        # hping3 source port bypass
        if check_tool('hping3'):
            for sport, sport_name in [(53, "DNS"), (80, "HTTP")]:
                hping_output = run_command(
                    f"hping3 -S -p 80 -s {sport} -c 3 {self.target} 2>/dev/null",
                    timeout=30
                )
                
                self.rm.save_file(f"bypass_hping_sport_{sport}.txt", hping_output, "firewall")
                
                success = 'SA' in hping_output or 'flags=SA' in hping_output
                results.append({
                    'technique': f'hping3 Source Port {sport} ({sport_name})',
                    'success': success,
                    'detail': f"SYN-ACK received!" if success else "No response",
                    'ports': ['80'] if success else []
                })
        
        return results
    
    def _packet_fragmentation(self):
        """تجاوز بتقطيع الحزم"""
        results = []
        
        # التجزئة الأساسية
        frag_output = run_command(
            f"nmap -Pn -sS -f -p80,443,22,8080 {self.target} 2>/dev/null",
            timeout=120
        )
        self.rm.save_file("bypass_fragmentation_f.txt", frag_output, "firewall")
        
        frag_ports = re.findall(r'(\d+)/tcp\s+open', frag_output)
        results.append({
            'technique': 'Basic Fragmentation (-f)',
            'success': len(frag_ports) > 0,
            'detail': f"Found: {', '.join(frag_ports)}" if frag_ports else "No bypass",
            'ports': frag_ports
        })
        
        # تجزئة مضاعفة
        frag2_output = run_command(
            f"nmap -Pn -sS -ff -p80,443,22,8080 {self.target} 2>/dev/null",
            timeout=120
        )
        self.rm.save_file("bypass_fragmentation_ff.txt", frag2_output, "firewall")
        
        frag2_ports = re.findall(r'(\d+)/tcp\s+open', frag2_output)
        results.append({
            'technique': 'Double Fragmentation (-ff)',
            'success': len(frag2_ports) > 0,
            'detail': f"Found: {', '.join(frag2_ports)}" if frag2_ports else "No bypass",
            'ports': frag2_ports
        })
        
        if frag_ports or frag2_ports:
            all_frag_ports = list(set(frag_ports + frag2_ports))
            print_found(f"Fragmentation bypass - Ports: {', '.join(all_frag_ports)}")
        
        return results
    
    def _idle_scan(self):
        """Idle/Zombie Scan - فحص من خلال جهاز وسيط"""
        results = []
        
        print_status("Looking for zombie hosts for idle scan...")
        
        # البحث عن zombie hosts في نفس الشبكة
        try:
            target_ip = socket.gethostbyname(self.target)
            ip_parts = target_ip.split('.')
            network_base = '.'.join(ip_parts[:3])
        except:
            network_base = "192.168.1"
        
        # البحث عن مضيفين نشطين
        zombie_scan = run_command(
            f"nmap -Pn -n --ip-proto 0 {network_base}.1-20 2>/dev/null | "
            f"grep -E 'open|closed'",
            timeout=60
        )
        
        # اختبار zombie hosts محتملة
        potential_zombies = [
            f"{network_base}.1",
            f"{network_base}.254",
        ]
        
        zombie_found = False
        zombie_host = None
        
        for zombie in potential_zombies:
            if zombie == self.target:
                continue
            
            # فحص IPID للـ zombie
            ipid_check = run_command(
                f"nmap -Pn -O {zombie} 2>/dev/null | grep -i 'ip id'",
                timeout=30
            )
            
            if ipid_check:
                # محاولة idle scan
                idle_output = run_command(
                    f"nmap -Pn -sI {zombie} -p80,443,22 {self.target} 2>/dev/null",
                    timeout=120
                )
                
                self.rm.save_file(f"bypass_idle_scan_{zombie.replace('.','_')}.txt", 
                                 idle_output, "firewall")
                
                idle_ports = re.findall(r'(\d+)/tcp\s+open', idle_output)
                
                if idle_ports:
                    zombie_found = True
                    zombie_host = zombie
                    results.append({
                        'technique': f'Idle Scan via zombie {zombie}',
                        'success': True,
                        'detail': f"Found ports via zombie: {', '.join(idle_ports)}",
                        'ports': idle_ports
                    })
                    print_found(f"Idle scan via {zombie} - Found: {', '.join(idle_ports)}")
                    break
        
        if not zombie_found:
            results.append({
                'technique': 'Idle Scan',
                'success': False,
                'detail': 'No suitable zombie host found',
                'ports': []
            })
        
        return results
    
    def _http_header_bypass(self):
        """تجاوز WAF بتعديل HTTP Headers"""
        results = []
        
        # قائمة الـ headers للتجاوز
        bypass_headers = [
            # IP Spoofing Headers
            {
                'name': 'X-Forwarded-For Bypass',
                'headers': '-H "X-Forwarded-For: 127.0.0.1" -H "X-Real-IP: 127.0.0.1"'
            },
            {
                'name': 'Local IP Bypass',
                'headers': '-H "X-Originating-IP: 127.0.0.1" -H "X-Remote-IP: 127.0.0.1" -H "X-Client-IP: 127.0.0.1"'
            },
            {
                'name': 'Internal Network Bypass',
                'headers': '-H "X-Forwarded-For: 192.168.0.1" -H "X-Forwarded-Host: localhost"'
            },
            # User Agent Bypass
            {
                'name': 'Googlebot User-Agent',
                'headers': '-H "User-Agent: Googlebot/2.1 (+http://www.google.com/bot.html)"'
            },
            {
                'name': 'Custom Security Scanner UA',
                'headers': '-H "User-Agent: Mozilla/5.0 (compatible; SecurityScanner/1.0)"'
            },
            # Protocol Bypass
            {
                'name': 'HTTP/1.0 Bypass',
                'headers': '--http1.0'
            },
            # Host Header Manipulation
            {
                'name': 'Host Header Bypass',
                'headers': f'-H "Host: localhost" -H "X-Forwarded-Host: {self.target}"'
            },
            # Encoding Bypass
            {
                'name': 'Accept-Encoding Bypass',
                'headers': '-H "Accept-Encoding: identity" -H "Accept: text/html"'
            },
            # Referer Bypass
            {
                'name': 'Trusted Referer Bypass',
                'headers': f'-H "Referer: https://{self.target}/"'
            },
            # CF Bypass
            {
                'name': 'Cloudflare Bypass Headers',
                'headers': '-H "CF-Connecting-IP: 127.0.0.1" -H "True-Client-IP: 127.0.0.1"'
            }
        ]
        
        # test payloads
        test_paths = ["/", "/admin", "/wp-admin", "/.env", "/robots.txt"]
        
        bypass_report = []
        
        for header_config in bypass_headers:
            name = header_config['name']
            headers = header_config['headers']
            
            success_paths = []
            
            for path in test_paths[:2]:  # اختبار أول مسارين للسرعة
                url = f"http://{self.target}{path}"
                
                cmd = f"curl -s -o /dev/null -w '%{{http_code}}|%{{size_download}}' -k -L --max-time 10 {headers} '{url}' 2>/dev/null"
                output = run_command(cmd, timeout=15)
                
                if '|' in output:
                    status, size = output.strip().split('|')
                    
                    bypass_report.append({
                        'technique': name,
                        'path': path,
                        'status': status,
                        'size': size
                    })
                    
                    # إذا كان الرد 200 بدلاً من 403/406/429
                    if status == '200':
                        success_paths.append(f"{path} ({status})")
            
            results.append({
                'technique': f'HTTP Header: {name}',
                'success': len(success_paths) > 0,
                'detail': f"Accessible: {', '.join(success_paths)}" if success_paths else "Blocked",
                'ports': []
            })
            
            if success_paths:
                print_found(f"Header bypass '{name}' - Accessible: {', '.join(success_paths)}")
        
        # WAF Bypass بتشفير URL
        encoding_bypasses = [
            ('URL Double Encoding', '/%2fadmin'),
            ('Unicode Bypass', '/\u0061dmin'),
            ('Path Traversal', '/./admin/./'),
            ('Null Byte', '/admin%00.html'),
            ('Tab Char', '/ad\tmin'),
        ]
        
        for enc_name, enc_path in encoding_bypasses:
            url = f"http://{self.target}{enc_path}"
            cmd = f"curl -s -o /dev/null -w '%{{http_code}}' -k --max-time 10 '{url}' 2>/dev/null"
            output = run_command(cmd, timeout=15)
            
            status = output.strip()
            results.append({
                'technique': f'Encoding: {enc_name}',
                'success': status == '200',
                'detail': f"Status: {status}",
                'ports': []
            })
            
            if status == '200':
                print_found(f"Encoding bypass '{enc_name}' returned 200!")
        
        # حفظ تقرير كامل
        self.rm.save_file("http_bypass_report.json", 
                         json.dumps(bypass_report, indent=2), "firewall")
        
        return results
    
    def _timing_evasion(self):
        """التهرب بالتوقيت"""
        results = []
        
        # التوقيت البطيء جداً
        slow_output = run_command(
            f"nmap -Pn -T1 -sS -p80,443,22,8080 {self.target} 2>/dev/null",
            timeout=600
        )
        self.rm.save_file("bypass_timing_t1.txt", slow_output, "firewall")
        
        t1_ports = re.findall(r'(\d+)/tcp\s+open', slow_output)
        results.append({
            'technique': 'Slow Timing (T1 - Paranoid)',
            'success': len(t1_ports) > 0,
            'detail': f"Found: {', '.join(t1_ports)}" if t1_ports else "No additional ports",
            'ports': t1_ports
        })
        
        if t1_ports:
            print_found(f"Slow timing bypass - Ports: {', '.join(t1_ports)}")
        
        # التوقيت المتناوب
        staggered_output = run_command(
            f"nmap -Pn --scan-delay 2s -sS -p80,443,22,8080 {self.target} 2>/dev/null",
            timeout=300
        )
        self.rm.save_file("bypass_timing_delay.txt", staggered_output, "firewall")
        
        delay_ports = re.findall(r'(\d+)/tcp\s+open', staggered_output)
        results.append({
            'technique': 'Staggered Timing (--scan-delay 2s)',
            'success': len(delay_ports) > 0,
            'detail': f"Found: {', '.join(delay_ports)}" if delay_ports else "No additional ports",
            'ports': delay_ports
        })
        
        return results
    
    def _protocol_bypass(self):
        """تجاوز على مستوى البروتوكول"""
        results = []
        
        # IPv6 Bypass
        ipv6_output = run_command(
            f"nmap -6 -Pn -sS -p80,443,22 {self.target} 2>/dev/null",
            timeout=60
        )
        self.rm.save_file("bypass_ipv6.txt", ipv6_output, "firewall")
        
        ipv6_ports = re.findall(r'(\d+)/tcp\s+open', ipv6_output)
        results.append({
            'technique': 'IPv6 Bypass',
            'success': len(ipv6_ports) > 0,
            'detail': f"IPv6 ports: {', '.join(ipv6_ports)}" if ipv6_ports else "IPv6 not available",
            'ports': ipv6_ports
        })
        
        # FTP Bounce Scan
        ftp_bounce = run_command(
            f"nmap -Pn -b anonymous@{self.target} -p80,443,22 {self.target} 2>/dev/null",
            timeout=60
        )
        self.rm.save_file("bypass_ftp_bounce.txt", ftp_bounce, "firewall")
        
        bounce_ports = re.findall(r'(\d+)/tcp\s+open', ftp_bounce)
        results.append({
            'technique': 'FTP Bounce Scan',
            'success': len(bounce_ports) > 0,
            'detail': f"Bounce ports: {', '.join(bounce_ports)}" if bounce_ports else "FTP bounce not available",
            'ports': bounce_ports
        })
        
        # SCTP INIT Scan
        sctp_output = run_command(
            f"nmap -Pn -sY -p80,443 {self.target} 2>/dev/null",
            timeout=60
        )
        self.rm.save_file("bypass_sctp.txt", sctp_output, "firewall")
        
        sctp_ports = re.findall(r'(\d+)/sctp\s+open', sctp_output)
        results.append({
            'technique': 'SCTP INIT Scan',
            'success': len(sctp_ports) > 0,
            'detail': f"SCTP ports: {', '.join(sctp_ports)}" if sctp_ports else "No SCTP ports",
            'ports': sctp_ports
        })
        
        # NULL Scan (التهرب من stateless firewalls)
        null_output = run_command(
            f"nmap -Pn -sN -p80,443,22,8080 {self.target} 2>/dev/null",
            timeout=120
        )
        self.rm.save_file("bypass_null_scan.txt", null_output, "firewall")
        
        null_ports = re.findall(r'(\d+)/tcp\s+open', null_output)
        results.append({
            'technique': 'NULL Scan (-sN)',
            'success': len(null_ports) > 0,
            'detail': f"NULL scan ports: {', '.join(null_ports)}" if null_ports else "No ports via NULL scan",
            'ports': null_ports
        })
        
        # FIN Scan
        fin_output = run_command(
            f"nmap -Pn -sF -p80,443,22,8080 {self.target} 2>/dev/null",
            timeout=120
        )
        self.rm.save_file("bypass_fin_scan.txt", fin_output, "firewall")
        
        fin_ports = re.findall(r'(\d+)/tcp\s+open', fin_output)
        results.append({
            'technique': 'FIN Scan (-sF)',
            'success': len(fin_ports) > 0,
            'detail': f"FIN scan ports: {', '.join(fin_ports)}" if fin_ports else "No ports via FIN scan",
            'ports': fin_ports
        })
        
        # XMAS Scan
        xmas_output = run_command(
            f"nmap -Pn -sX -p80,443,22,8080 {self.target} 2>/dev/null",
            timeout=120
        )
        self.rm.save_file("bypass_xmas_scan.txt", xmas_output, "firewall")
        
        xmas_ports = re.findall(r'(\d+)/tcp\s+open', xmas_output)
        results.append({
            'technique': 'XMAS Scan (-sX)',
            'success': len(xmas_ports) > 0,
            'detail': f"XMAS scan ports: {', '.join(xmas_ports)}" if xmas_ports else "No ports via XMAS scan",
            'ports': xmas_ports
        })
        
        # تحديث القائمة
        all_protocol_ports = []
        for r in results:
            all_protocol_ports.extend(r.get('ports', []))
        
        if all_protocol_ports:
            unique_ports = list(set([int(p) for p in all_protocol_ports]))
            self.firewall_info['open_ports_after_bypass'].extend(unique_ports)
            print_found(f"Protocol bypass discovered ports: {', '.join(map(str, unique_ports))}")
        
        return results
    
    def _generate_report(self):
        """إنشاء تقرير جدار الحماية"""
        fw = self.firewall_info
        
        report = "### Firewall Detection & Bypass Results\n\n"
        
        # حالة الكشف
        if fw['detected']:
            report += f"**🔥 Firewall Detected!**\n\n"
            report += f"| Property | Value |\n"
            report += f"|----------|-------|\n"
            report += f"| **Vendor** | {fw.get('vendor', 'Unknown')} |\n"
            report += f"| **Type** | {fw.get('type', 'Unknown')} |\n"
            report += f"| **Confidence** | {fw.get('confidence', 0)}% |\n"
        else:
            report += "**No obvious firewall detected** (or very well hidden)\n\n"
        
        # الأدلة
        if fw.get('evidence'):
            report += "\n#### Evidence\n\n"
            for ev in fw['evidence'][:10]:
                report += f"- {ev}\n"
        
        # نتائج التجاوز
        bypass_results = fw.get('bypass_results', [])
        if bypass_results:
            successful = [r for r in bypass_results if r.get('success')]
            failed = [r for r in bypass_results if not r.get('success')]
            
            report += f"\n#### Bypass Techniques ({len(bypass_results)} tested)\n\n"
            report += f"| Result | Count |\n"
            report += f"|--------|-------|\n"
            report += f"| ✅ Successful | {len(successful)} |\n"
            report += f"| ❌ Failed | {len(failed)} |\n"
            
            if successful:
                report += "\n**Successful Bypasses:**\n\n"
                for r in successful:
                    report += f"- ✅ **{r['technique']}**: {r.get('detail', '')}\n"
        
        # المنافذ المكتشفة عبر التجاوز
        bypass_ports = fw.get('open_ports_after_bypass', [])
        if bypass_ports:
            report += f"\n#### Ports Discovered via Bypass\n\n"
            report += f"`{', '.join(map(str, sorted(set(bypass_ports))))}`\n"
        
        report += "\n*Check `11_firewall/` directory for detailed bypass results.*\n"
        
        self.rm.append_report("Firewall Detection & Bypass", report)
        
        # طباعة ملخص
        print(f"""
{C.WHITE}╔════════════════════════════════════════════════════════════╗
║              🔥 FIREWALL ANALYSIS SUMMARY                  ║
╠════════════════════════════════════════════════════════════╣{C.END}
{C.WHITE}║{C.END}  Detected:    {C.RED if fw['detected'] else C.GREEN}{'YES - ' + str(fw.get('vendor','')) if fw['detected'] else 'NO':<45}{C.WHITE}║{C.END}
{C.WHITE}║{C.END}  Techniques:  {C.CYAN}{len(bypass_results):<45}{C.WHITE}║{C.END}
{C.WHITE}║{C.END}  Bypassed:    {C.GREEN}{len([r for r in bypass_results if r.get('success')]):<45}{C.WHITE}║{C.END}
{C.WHITE}║{C.END}  New Ports:   {C.YELLOW}{', '.join(map(str, sorted(set(bypass_ports))))[:44] if bypass_ports else 'None':<45}{C.WHITE}║{C.END}
{C.WHITE}╚════════════════════════════════════════════════════════════╝{C.END}
        """)


# ═══════════════════════════════════════════════════════════════
# PORT SCANNER
# ═══════════════════════════════════════════════════════════════
class PortScanner:
    def __init__(self, results_manager):
        self.rm = results_manager
        self.target = results_manager.target
    
    def run_all(self):
        print_section("PORT SCANNING")
        
        self.quick_scan()
        
        if len(self.rm.get_open_ports()) < 10:
            self.full_tcp_scan()
        
        if self.rm.get_open_ports():
            self.service_detection()
        
        self.os_detection()
        self.udp_scan()
        self.default_scripts_scan()
        self._generate_report()
        
        return self.rm.get_open_ports()
    
    def quick_scan(self):
        self.rm.log("Quick scan: Top 1000 ports", "INFO")
        
        cmd = f"nmap -Pn -T4 -F --open {self.target}"
        output = run_command(cmd, timeout=300)
        
        self.rm.save_file("01_quick_scan.txt", output, "nmap")
        self._parse_nmap_output(output)
        
        port_count = len(self.rm.get_open_ports())
        self.rm.log(f"Quick scan found {port_count} open ports", "SUCCESS")
    
    def full_tcp_scan(self):
        self.rm.log("Full TCP scan: All 65535 ports...", "INFO")
        
        cmd = f"nmap -Pn -p- --min-rate=1000 -T4 --open {self.target}"
        output = run_command(cmd, timeout=1800)
        
        self.rm.save_file("02_full_tcp_scan.txt", output, "nmap")
        self._parse_nmap_output(output)
        
        port_count = len(self.rm.get_open_ports())
        self.rm.log(f"Full scan found {port_count} open TCP ports", "SUCCESS")
    
    def service_detection(self):
        ports = self.rm.get_open_ports()
        if not ports:
            return
        
        ports_to_scan = ports[:100]
        ports_str = ','.join(map(str, ports_to_scan))
        
        self.rm.log(f"Service detection on {len(ports_to_scan)} ports...", "INFO")
        
        cmd = f"nmap -Pn -sV -sC -p{ports_str} --version-intensity 5 {self.target}"
        output = run_command(cmd, timeout=900)
        
        self.rm.save_file("03_service_detection.txt", output, "nmap")
        self._parse_service_detection(output)
        
        self.rm.log(f"Detected {len(self.rm.data['services'])} services", "SUCCESS")
    
    def os_detection(self):
        self.rm.log("OS detection...", "INFO")
        
        cmd = f"nmap -Pn -O --osscan-guess {self.target}"
        output = run_command(cmd, timeout=300)
        
        self.rm.save_file("04_os_detection.txt", output, "nmap")
        
        os_match = re.search(r'OS details:\s*(.+)', output)
        if os_match:
            os_info = os_match.group(1).strip()
            self.rm.data['os_info'] = os_info
            self.rm.log(f"OS detected: {os_info}", "FOUND")
    
    def udp_scan(self):
        self.rm.log("UDP scan: Top 200 ports...", "INFO")
        
        cmd = f"nmap -Pn -sU --top-ports 200 -T4 --open {self.target}"
        output = run_command(cmd, timeout=600)
        
        self.rm.save_file("05_udp_scan.txt", output, "nmap")
        self._parse_nmap_output(output, protocol='udp')
        
        udp_count = len(self.rm.get_open_ports('udp'))
        self.rm.log(f"Found {udp_count} open UDP ports", "SUCCESS")
    
    def default_scripts_scan(self):
        ports = self.rm.get_open_ports()
        if not ports:
            return
        
        important_ports = [21, 22, 23, 25, 53, 80, 110, 111, 135, 139, 143, 
                         443, 445, 993, 995, 1433, 1521, 3306, 3389, 5432, 
                         5900, 6379, 8080, 8443, 27017]
        
        ports_to_scan = [p for p in ports if p in important_ports]
        if not ports_to_scan:
            ports_to_scan = ports[:20]
        
        ports_str = ','.join(map(str, ports_to_scan))
        
        self.rm.log(f"Running default scripts on {len(ports_to_scan)} ports...", "INFO")
        
        cmd = f"nmap -Pn -sV -sC -p{ports_str} {self.target}"
        output = run_command(cmd, timeout=600)
        
        self.rm.save_file("06_scripts_scan.txt", output, "nmap")
    
    def _parse_nmap_output(self, output, protocol='tcp'):
        pattern = rf'(\d+)/{protocol}\s+(open|open\|filtered)\s+(\S+)'
        
        for match in re.finditer(pattern, output, re.IGNORECASE):
            port = int(match.group(1))
            state = match.group(2)
            service = match.group(3)
            
            self.rm.add_port(port, protocol, service, '', state)
            self.rm.log(f"Port {port}/{protocol} - {service}", "FOUND")
    
    def _parse_service_detection(self, output):
        pattern = r'(\d+)/tcp\s+open\s+(\S+)\s*(.*)'
        
        for match in re.finditer(pattern, output):
            port = int(match.group(1))
            service = match.group(2)
            version_info = match.group(3).strip() if match.group(3) else ''
            
            service_data = {
                'service': service,
                'version': version_info,
                'port': port
            }
            
            self.rm.add_service(port, service_data)
            
            for p in self.rm.data['ports']['tcp']:
                if p['port'] == port:
                    p['service'] = service
                    p['version'] = version_info
                    break
    
    def _generate_report(self):
        tcp_ports = self.rm.data['ports']['tcp']
        udp_ports = self.rm.data['ports']['udp']
        
        report = "### Open Ports\n\n"
        
        report += "#### TCP Ports\n\n"
        if tcp_ports:
            report += "| Port | Service | Version |\n"
            report += "|------|---------|--------|\n"
            for p in sorted(tcp_ports, key=lambda x: x['port']):
                report += f"| {p['port']} | {p['service']} | {p.get('version', '')[:50]} |\n"
        else:
            report += "No open TCP ports found.\n"
        
        report += "\n#### UDP Ports\n\n"
        if udp_ports:
            report += "| Port | Service |\n"
            report += "|------|--------|\n"
            for p in sorted(udp_ports, key=lambda x: x['port']):
                report += f"| {p['port']} | {p['service']} |\n"
        else:
            report += "No open UDP ports found.\n"
        
        if self.rm.data['os_info']:
            report += f"\n#### Operating System\n\n`{self.rm.data['os_info']}`\n"
        
        self.rm.append_report("Port Scanning Results", report)


# ═══════════════════════════════════════════════════════════════
# WEB ENUMERATOR
# ═══════════════════════════════════════════════════════════════
class WebEnumerator:
    HTTP_PORTS = [80, 8080, 8000, 8888, 3000, 5000, 9000, 8081, 8082, 8008, 81, 82, 83, 84, 85, 8001, 8002, 9090, 8181]
    HTTPS_PORTS = [443, 8443, 4443, 9443, 444, 8444]
    
    def __init__(self, results_manager, open_ports):
        self.rm = results_manager
        self.target = results_manager.target
        self.open_ports = open_ports
        self.web_urls = []
        self._identify_web_services()
    
    def _identify_web_services(self):
        for port in self.open_ports:
            if port in self.HTTPS_PORTS:
                self.web_urls.append(f"https://{self.target}:{port}")
            elif port in self.HTTP_PORTS:
                self.web_urls.append(f"http://{self.target}:{port}")
            elif self._is_https(port):
                self.web_urls.append(f"https://{self.target}:{port}")
            else:
                self.web_urls.append(f"http://{self.target}:{port}")
        
        if 80 in self.open_ports and f"http://{self.target}:80" not in self.web_urls:
            self.web_urls.insert(0, f"http://{self.target}")
        if 443 in self.open_ports and f"https://{self.target}:443" not in self.web_urls:
            self.web_urls.insert(0, f"https://{self.target}")
        
        self.web_urls = list(set(self.web_urls))
    
    def _is_https(self, port):
        try:
            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            
            with socket.create_connection((self.target, port), timeout=3) as sock:
                with context.wrap_socket(sock, server_hostname=self.target) as ssock:
                    return True
        except:
            return False
    
    def run_all(self):
        if not self.web_urls:
            self.rm.log("No web services detected", "WARNING")
            return
        
        print_section("WEB ENUMERATION")
        
        self.rm.log(f"Found {len(self.web_urls)} potential web URLs", "INFO")
        
        for url in self.web_urls:
            self._enumerate_url(url)
        
        self.virtual_host_enum()
        self._generate_report()
    
    def _enumerate_url(self, url):
        print(f"\n{C.WHITE}{'─' * 50}{C.END}")
        print(f"{C.CYAN}[Target]{C.END} {url}")
        print(f"{C.WHITE}{'─' * 50}{C.END}\n")
        
        port = urlparse(url).port or (443 if url.startswith('https') else 80)
        prefix = f"port_{port}"
        
        self.check_headers(url, prefix)
        self.technology_detection(url, prefix)
        
        if url.startswith('https'):
            self.ssl_scan(url, prefix)
        
        self.cms_detection(url, prefix)
        self.directory_bruteforce(url, prefix)
        self.nikto_scan(url, prefix)
    
    def check_headers(self, url, prefix):
        self.rm.log(f"Checking HTTP headers...", "INFO")
        
        output = run_command(f"curl -s -I -k -L --max-time 10 {url}")
        self.rm.save_file(f"{prefix}_headers.txt", output, "web")
        
        security_headers = {
            'X-Frame-Options': 'Clickjacking protection',
            'X-Content-Type-Options': 'MIME sniffing protection',
            'X-XSS-Protection': 'XSS filter',
            'Strict-Transport-Security': 'HTTPS enforcement',
            'Content-Security-Policy': 'Content security policy',
        }
        
        missing_headers = []
        for header, desc in security_headers.items():
            if header.lower() not in output.lower():
                missing_headers.append(f"{header}")
        
        if missing_headers:
            self.rm.add_finding("Web Security", "Missing Security Headers", 
                               f"Missing: {', '.join(missing_headers)}", "medium")
        
        server_match = re.search(r'Server:\s*(.+)', output, re.IGNORECASE)
        if server_match:
            self.rm.log(f"Server: {server_match.group(1).strip()}", "FOUND")
    
    def technology_detection(self, url, prefix):
        if not check_tool('whatweb'):
            return
        
        self.rm.log("Detecting technologies...", "INFO")
        
        output = run_command(f"whatweb -a 3 --color=never {url}", timeout=60)
        self.rm.save_file(f"{prefix}_whatweb.txt", output, "web")
    
    def ssl_scan(self, url, prefix):
        host = urlparse(url).netloc.split(':')[0]
        port = urlparse(url).port or 443
        
        if check_tool('sslscan'):
            self.rm.log("Scanning SSL/TLS...", "INFO")
            
            output = run_command(f"sslscan --no-colour {host}:{port}", timeout=120)
            self.rm.save_file(f"{prefix}_sslscan.txt", output, "web")
    
    def cms_detection(self, url, prefix):
        self.rm.log("Detecting CMS...", "INFO")
        
        cms_checks = {
            'WordPress': ['/wp-admin/', '/wp-content/', '/wp-login.php'],
            'Joomla': ['/administrator/', '/components/'],
            'Drupal': ['/core/', '/sites/default/'],
        }
        
        detected_cms = None
        
        for cms, paths in cms_checks.items():
            for path in paths:
                check_url = url.rstrip('/') + path
                result = run_command(f"curl -s -o /dev/null -w '%{{http_code}}' -k --max-time 5 {check_url}")
                
                if result.strip() in ['200', '301', '302', '403']:
                    detected_cms = cms
                    self.rm.log(f"CMS Detected: {cms}", "FOUND")
                    self.rm.data['web_apps'].append({'url': url, 'cms': cms})
                    break
            
            if detected_cms:
                break
        
        if detected_cms == 'WordPress' and check_tool('wpscan'):
            output = run_command(f"wpscan --url {url} -e ap,at,u --no-banner --random-user-agent 2>/dev/null", timeout=300)
            self.rm.save_file(f"{prefix}_wpscan.txt", output, "web")
    
    def directory_bruteforce(self, url, prefix):
        wordlist = find_wordlist('dirs_small')
        if not wordlist:
            return
        
        self.rm.log("Directory bruteforce...", "INFO")
        
        output = ""
        
        if check_tool('gobuster'):
            output = run_command(
                f"gobuster dir -u {url} -w {wordlist} -t 30 -k -q "
                f"-x php,html,txt,asp,aspx,jsp --no-error 2>/dev/null",
                timeout=300
            )
        elif check_tool('dirb'):
            output = run_command(f"dirb {url} {wordlist} -S -w", timeout=300)
        
        if output:
            self.rm.save_file(f"{prefix}_directories.txt", output, "web")
    
    def nikto_scan(self, url, prefix):
        if not check_tool('nikto'):
            return
        
        self.rm.log("Running Nikto scan...", "INFO")
        
        output = run_command(f"nikto -h {url} -C all -nointeractive -maxtime 300 2>/dev/null", timeout=400)
        self.rm.save_file(f"{prefix}_nikto.txt", output, "web")
    
    def virtual_host_enum(self):
        if not check_tool('gobuster'):
            return
        
        wordlist = find_wordlist('subdomains')
        if not wordlist:
            return
        
        self.rm.log("Enumerating virtual hosts...", "INFO")
        
        url = f"http://{self.target}"
        output = run_command(
            f"gobuster vhost -u {url} -w {wordlist} -q --timeout 5s 2>/dev/null",
            timeout=300
        )
        
        if output and 'Found' in output:
            self.rm.save_file("vhosts.txt", output, "web")
    
    def _generate_report(self):
        report = "### Web Applications\n\n"
        
        if self.web_urls:
            report += "| URL | CMS |\n|-----|-----|\n"
            for url in self.web_urls:
                cms = "N/A"
                for app in self.rm.data.get('web_apps', []):
                    if app['url'] == url:
                        cms = app.get('cms', 'N/A')
                report += f"| {url} | {cms} |\n"
        else:
            report += "No web applications found.\n"
        
        self.rm.append_report("Web Enumeration Results", report)


# ═══════════════════════════════════════════════════════════════
# SMB ENUMERATOR
# ═══════════════════════════════════════════════════════════════
class SMBEnumerator:
    SMB_PORTS = [139, 445]
    
    def __init__(self, results_manager, open_ports):
        self.rm = results_manager
        self.target = results_manager.target
        self.has_smb = any(p in open_ports for p in self.SMB_PORTS)
    
    def run_all(self):
        if not self.has_smb:
            return
        
        print_section("SMB ENUMERATION")
        
        self.smb_version()
        self.enumerate_shares()
        self.enumerate_users()
        self.enum4linux()
        self.vuln_check()
        self._generate_report()
    
    def smb_version(self):
        self.rm.log("Detecting SMB version...", "INFO")
        output = run_command(f"nmap -Pn -p445 --script=smb-protocols {self.target}")
        self.rm.save_file("smb_version.txt", output, "smb")
    
    def enumerate_shares(self):
        self.rm.log("Enumerating SMB shares...", "INFO")
        
        if check_tool('smbclient'):
            output = run_command(f"smbclient -L //{self.target} -N 2>/dev/null")
            self.rm.save_file("smbclient_shares.txt", output, "smb")
            
            shares = re.findall(r'^\s*(\S+)\s+Disk', output, re.MULTILINE)
            for share in shares:
                self.rm.data['smb']['shares'].append(share)
                self.rm.log(f"Share: {share}", "FOUND")
        
        if check_tool('smbmap'):
            output = run_command(f"smbmap -H {self.target}")
            self.rm.save_file("smbmap.txt", output, "smb")
    
    def enumerate_users(self):
        self.rm.log("Enumerating SMB users...", "INFO")
        
        if check_tool('rpcclient'):
            output = run_command(f"rpcclient -U '' -N {self.target} -c 'enumdomusers' 2>/dev/null")
            self.rm.save_file("rpcclient_users.txt", output, "smb")
            
            users = re.findall(r'user:\[([^\]]+)\]', output)
            for user in users:
                self.rm.data['smb']['users'].append(user)
                self.rm.log(f"User: {user}", "FOUND")
    
    def enum4linux(self):
        if not check_tool('enum4linux'):
            return
        
        self.rm.log("Running enum4linux...", "INFO")
        output = run_command(f"enum4linux -a {self.target}", timeout=600)
        self.rm.save_file("enum4linux.txt", output, "smb")
    
    def vuln_check(self):
        self.rm.log("Checking SMB vulnerabilities...", "INFO")
        output = run_command(f"nmap -Pn -p139,445 --script=smb-vuln-* {self.target}")
        self.rm.save_file("smb_vulns.txt", output, "smb")
        
        if 'VULNERABLE' in output.upper():
            vulns = re.findall(r'(smb-vuln-\S+)', output, re.IGNORECASE)
            for vuln in vulns:
                self.rm.add_vulnerability(vuln, "critical", "SMB vulnerability", "nmap", 445)
    
    def _generate_report(self):
        smb_data = self.rm.data['smb']
        
        report = "### SMB Enumeration\n\n"
        report += "#### Shares\n\n"
        if smb_data['shares']:
            for share in smb_data['shares']:
                report += f"- `{share}`\n"
        else:
            report += "No shares found.\n"
        
        report += "\n#### Users\n\n"
        if smb_data['users']:
            for user in smb_data['users']:
                report += f"- `{user}`\n"
        else:
            report += "No users enumerated.\n"
        
        self.rm.append_report("SMB Enumeration Results", report)


# ═══════════════════════════════════════════════════════════════
# DNS ENUMERATOR
# ═══════════════════════════════════════════════════════════════
class DNSEnumerator:
    def __init__(self, results_manager, open_ports):
        self.rm = results_manager
        self.target = results_manager.target
        self.has_dns = 53 in open_ports
    
    def run_all(self):
        print_section("DNS ENUMERATION")
        
        self.dns_records()
        
        if self.has_dns:
            self.zone_transfer()
        
        self.subdomain_enum()
        self.reverse_dns()
        self._generate_report()
    
    def dns_records(self):
        self.rm.log("Querying DNS records...", "INFO")
        
        record_types = ['A', 'AAAA', 'MX', 'NS', 'TXT', 'SOA', 'CNAME', 'SRV']
        all_records = {}
        
        for rtype in record_types:
            output = run_command(f"dig {self.target} {rtype} +short")
            if output.strip():
                all_records[rtype] = output.strip().split('\n')
                self.rm.log(f"{rtype}: {len(all_records[rtype])} records", "FOUND")
        
        self.rm.data['dns']['records'] = all_records
        
        output_text = ""
        for rtype, records in all_records.items():
            output_text += f"\n=== {rtype} Records ===\n"
            for r in records:
                output_text += f"{r}\n"
        
        self.rm.save_file("dns_records.txt", output_text, "dns")
    
    def zone_transfer(self):
        self.rm.log("Attempting zone transfer...", "INFO")
        
        ns_output = run_command(f"dig {self.target} NS +short")
        ns_servers = ns_output.strip().split('\n') if ns_output.strip() else [self.target]
        
        for ns in ns_servers:
            ns = ns.rstrip('.')
            if not ns:
                continue
            
            output = run_command(f"dig axfr @{ns} {self.target}")
            
            if 'XFR size' in output:
                self.rm.save_file(f"zone_transfer_{ns}.txt", output, "dns")
                self.rm.add_vulnerability("DNS Zone Transfer", "high", 
                                         f"Zone transfer successful from {ns}", "dig", 53)
                self.rm.log(f"Zone transfer successful from {ns}!", "FOUND")
    
    def subdomain_enum(self):
        wordlist = find_wordlist('subdomains')
        if not wordlist:
            return
        
        self.rm.log("Enumerating subdomains...", "INFO")
        
        subdomains = []
        
        if check_tool('gobuster'):
            output = run_command(
                f"gobuster dns -d {self.target} -w {wordlist} -q 2>/dev/null",
                timeout=300
            )
            found = re.findall(r'Found:\s*(\S+)', output)
            subdomains.extend(found)
        
        subdomains = list(set(subdomains))
        self.rm.data['dns']['subdomains'] = subdomains
        
        for sub in subdomains[:20]:
            self.rm.log(f"Subdomain: {sub}", "FOUND")
        
        if subdomains:
            self.rm.save_file("subdomains.txt", '\n'.join(subdomains), "dns")
    
    def reverse_dns(self):
        try:
            socket.inet_aton(self.target)
            is_ip = True
        except:
            is_ip = False
        
        if is_ip:
            self.rm.log("Reverse DNS lookup...", "INFO")
            output = run_command(f"dig -x {self.target} +short")
            if output.strip():
                self.rm.log(f"Reverse DNS: {output.strip()}", "FOUND")
                self.rm.save_file("reverse_dns.txt", output, "dns")
    
    def _generate_report(self):
        dns_data = self.rm.data['dns']
        
        report = "### DNS Enumeration\n\n"
        report += "#### DNS Records\n\n"
        for rtype, records in dns_data.get('records', {}).items():
            report += f"**{rtype}:** {', '.join(records[:5])}\n"
        
        subs = dns_data.get('subdomains', [])
        report += f"\n#### Subdomains ({len(subs)} found)\n\n"
        for sub in subs[:10]:
            report += f"- `{sub}`\n"
        
        self.rm.append_report("DNS Enumeration Results", report)


# ═══════════════════════════════════════════════════════════════
# SERVICE ENUMERATOR
# ═══════════════════════════════════════════════════════════════
class ServiceEnumerator:
    def __init__(self, results_manager, open_ports, services):
        self.rm = results_manager
        self.target = results_manager.target
        self.ports = open_ports
        self.services = services
    
    def run_all(self):
        print_section("SERVICE ENUMERATION")
        
        if 21 in self.ports:
            self.ftp_enum()
        if 22 in self.ports:
            self.ssh_enum()
        if 23 in self.ports:
            self.telnet_enum()
        if any(p in self.ports for p in [25, 465, 587]):
            self.smtp_enum()
        if 161 in self.ports:
            self.snmp_enum()
        if any(p in self.ports for p in [389, 636]):
            self.ldap_enum()
        if 3306 in self.ports:
            self.mysql_enum()
        if 1433 in self.ports:
            self.mssql_enum()
        if 5432 in self.ports:
            self.postgres_enum()
        if 6379 in self.ports:
            self.redis_enum()
        if 27017 in self.ports:
            self.mongodb_enum()
        if 3389 in self.ports:
            self.rdp_enum()
        if any(p in self.ports for p in [5900, 5901, 5902]):
            self.vnc_enum()
        
        self._generate_report()
    
    def ftp_enum(self):
        self.rm.log("Enumerating FTP...", "INFO")
        output = run_command(f"nmap -Pn -p21 --script=ftp-anon,ftp-bounce,ftp-syst,ftp-vsftpd-backdoor {self.target}")
        self.rm.save_file("ftp.txt", output, "services")
        
        if "Anonymous FTP login allowed" in output:
            self.rm.add_vulnerability("FTP Anonymous Access", "high", "Anonymous FTP login allowed", "nmap", 21)
            self.rm.log("FTP Anonymous access allowed!", "FOUND")
    
    def ssh_enum(self):
        self.rm.log("Enumerating SSH...", "INFO")
        output = run_command(f"nmap -Pn -p22 --script=ssh-hostkey,ssh-auth-methods,ssh2-enum-algos {self.target}")
        self.rm.save_file("ssh.txt", output, "services")
    
    def telnet_enum(self):
        self.rm.log("Enumerating Telnet...", "INFO")
        output = run_command(f"nmap -Pn -p23 --script=telnet-brute,telnet-encryption {self.target}")
        self.rm.save_file("telnet.txt", output, "services")
        self.rm.add_finding("Telnet", "Telnet Service Detected", "Telnet transmits data in cleartext", "high")
    
    def smtp_enum(self):
        self.rm.log("Enumerating SMTP...", "INFO")
        ports = ','.join([str(p) for p in [25, 465, 587] if p in self.ports])
        output = run_command(f"nmap -Pn -p{ports} --script=smtp-commands,smtp-enum-users,smtp-open-relay {self.target}")
        self.rm.save_file("smtp.txt", output, "services")
        
        if "open relay" in output.lower():
            self.rm.add_vulnerability("SMTP Open Relay", "high", "SMTP is an open relay", "nmap", 25)
    
    def snmp_enum(self):
        self.rm.log("Enumerating SNMP...", "INFO")
        
        communities = ['public', 'private', 'community', 'manager']
        
        for comm in communities:
            if check_tool('snmpwalk'):
                output = run_command(f"snmpwalk -v2c -c {comm} {self.target} 2>/dev/null | head -50", timeout=30)
                if output.strip() and "Timeout" not in output:
                    self.rm.log(f"SNMP community '{comm}' accessible!", "FOUND")
                    self.rm.save_file(f"snmp_{comm}.txt", output, "snmp")
                    self.rm.add_vulnerability(f"SNMP Community: {comm}", "high", 
                                             f"Community string '{comm}' accessible", "snmpwalk", 161)
    
    def ldap_enum(self):
        self.rm.log("Enumerating LDAP...", "INFO")
        output = run_command(f"nmap -Pn -p389,636 --script=ldap-rootdse,ldap-search {self.target}")
        self.rm.save_file("ldap.txt", output, "ldap")
        
        if check_tool('ldapsearch'):
            output2 = run_command(f"ldapsearch -x -H ldap://{self.target} -b '' -s base namingContexts 2>/dev/null")
            self.rm.save_file("ldap_anonymous.txt", output2, "ldap")
            
            if "namingContexts" in output2:
                self.rm.add_vulnerability("LDAP Anonymous Bind", "high", 
                                         "Anonymous LDAP bind is allowed", "ldapsearch", 389)
    
    def mysql_enum(self):
        self.rm.log("Enumerating MySQL...", "INFO")
        output = run_command(f"nmap -Pn -p3306 --script=mysql-* {self.target}")
        self.rm.save_file("mysql.txt", output, "services")
    
    def mssql_enum(self):
        self.rm.log("Enumerating MSSQL...", "INFO")
        output = run_command(f"nmap -Pn -p1433 --script=ms-sql-* {self.target}")
        self.rm.save_file("mssql.txt", output, "services")
    
    def postgres_enum(self):
        self.rm.log("Enumerating PostgreSQL...", "INFO")
        output = run_command(f"nmap -Pn -p5432 --script=pgsql-brute {self.target}")
        self.rm.save_file("postgres.txt", output, "services")
    
    def redis_enum(self):
        self.rm.log("Enumerating Redis...", "INFO")
        output = run_command(f"nmap -Pn -p6379 --script=redis-* {self.target}")
        self.rm.save_file("redis.txt", output, "services")
        
        if "no password" in output.lower() or "redis_version" in output:
            self.rm.add_vulnerability("Redis No Authentication", "critical", 
                                     "Redis accessible without auth", "nmap", 6379)
    
    def mongodb_enum(self):
        self.rm.log("Enumerating MongoDB...", "INFO")
        output = run_command(f"nmap -Pn -p27017 --script=mongodb-* {self.target}")
        self.rm.save_file("mongodb.txt", output, "services")
    
    def rdp_enum(self):
        self.rm.log("Enumerating RDP...", "INFO")
        output = run_command(f"nmap -Pn -p3389 --script=rdp-* {self.target}")
        self.rm.save_file("rdp.txt", output, "services")
        
        if "VULNERABLE" in output.upper():
            self.rm.add_vulnerability("RDP BlueKeep (CVE-2019-0708)", "critical", 
                                     "RDP BlueKeep vulnerability", "nmap", 3389)
    
    def vnc_enum(self):
        self.rm.log("Enumerating VNC...", "INFO")
        vnc_ports = ','.join([str(p) for p in [5900, 5901, 5902] if p in self.ports])
        output = run_command(f"nmap -Pn -p{vnc_ports} --script=vnc-* {self.target}")
        self.rm.save_file("vnc.txt", output, "services")
    
    def _generate_report(self):
        report = "### Service-Specific Enumeration\n\n"
        report += "Detailed results in `07_services/` directory.\n"
        self.rm.append_report("Service Enumeration Results", report)


# ═══════════════════════════════════════════════════════════════
# VULNERABILITY SCANNER
# ═══════════════════════════════════════════════════════════════
class VulnerabilityScanner:
    def __init__(self, results_manager, open_ports, services):
        self.rm = results_manager
        self.target = results_manager.target
        self.ports = open_ports
        self.services = services
    
    def run_all(self):
        print_section("VULNERABILITY SCANNING")
        
        self.nuclei_comprehensive()
        self.nmap_vuln_scan()
        self.searchsploit_search()
        self._generate_report()
    
    def nuclei_comprehensive(self):
        if not check_tool('nuclei'):
            self.rm.log("Nuclei not installed.", "WARNING")
            return
        
        self.rm.log("Starting comprehensive Nuclei scan...", "INFO")
        
        http_urls = []
        network_targets = []
        
        for port in self.ports:
            network_targets.append(f"{self.target}:{port}")
            
            if self._is_https_port(port):
                http_urls.append(f"https://{self.target}:{port}")
            elif self._is_http_port(port):
                http_urls.append(f"http://{self.target}:{port}")
        
        if 80 in self.ports:
            http_urls.insert(0, f"http://{self.target}")
        if 443 in self.ports:
            http_urls.insert(0, f"https://{self.target}")
        
        http_urls = list(set(http_urls))
        network_targets = list(set(network_targets))
        
        urls_file = os.path.join(self.rm.dirs['vulns'], 'http_urls.txt')
        targets_file = os.path.join(self.rm.dirs['vulns'], 'network_targets.txt')
        
        with open(urls_file, 'w') as f:
            f.write('\n'.join(http_urls))
        
        with open(targets_file, 'w') as f:
            f.write('\n'.join(network_targets))
        
        all_vulns = []
        
        if http_urls:
            self.rm.log("[1/4] HTTP vulnerabilities...", "INFO")
            output = run_command(
                f"nuclei -l {urls_file} -t http/ -severity low,medium,high,critical "
                f"-silent -nc -o {self.rm.dirs['vulns']}/nuclei_http.txt 2>/dev/null",
                timeout=900
            )
            all_vulns.extend(self._parse_nuclei(output))
        
        if http_urls:
            self.rm.log("[2/4] CVE scanning...", "INFO")
            output = run_command(
                f"nuclei -l {urls_file} -t cves/ -severity medium,high,critical "
                f"-silent -nc -o {self.rm.dirs['vulns']}/nuclei_cves.txt 2>/dev/null",
                timeout=600
            )
            all_vulns.extend(self._parse_nuclei(output))
        
        self.rm.log("[3/4] Network services...", "INFO")
        output = run_command(
            f"nuclei -l {targets_file} -t network/ -severity low,medium,high,critical "
            f"-silent -nc -o {self.rm.dirs['vulns']}/nuclei_network.txt 2>/dev/null",
            timeout=600
        )
        all_vulns.extend(self._parse_nuclei(output))
        
        if http_urls:
            self.rm.log("[4/4] Misconfigurations...", "INFO")
            output = run_command(
                f"nuclei -l {urls_file} -t default-logins/,misconfiguration/,exposures/ "
                f"-silent -nc -o {self.rm.dirs['vulns']}/nuclei_misconfig.txt 2>/dev/null",
                timeout=600
            )
            all_vulns.extend(self._parse_nuclei(output))
        
        self._summarize_nuclei(all_vulns)
    
    def _is_http_port(self, port):
        http_ports = [80, 8080, 8000, 8888, 3000, 5000, 9000, 8081, 8082, 8008, 
                     81, 82, 83, 84, 85, 8001, 8002, 9090, 8181]
        return port in http_ports
    
    def _is_https_port(self, port):
        https_ports = [443, 8443, 4443, 9443, 444, 8444]
        if port in https_ports:
            return True
        try:
            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            with socket.create_connection((self.target, port), timeout=2) as sock:
                with context.wrap_socket(sock) as ssock:
                    return True
        except:
            return False
    
    def _parse_nuclei(self, output):
        vulns = []
        
        if not output:
            return vulns
        
        for line in output.strip().split('\n'):
            if not line:
                continue
            
            match = re.search(r'\[(critical|high|medium|low|info)\]\s+\[([^\]]+)\]', line, re.IGNORECASE)
            
            if match:
                severity = match.group(1).lower()
                template = match.group(2)
                
                vuln = {'severity': severity, 'template': template, 'raw': line}
                vulns.append(vuln)
                
                added = self.rm.add_vulnerability(template, severity, line[:200], "nuclei")
                if added:
                    self.rm.log(f"  [{severity.upper()}] {template}", "FOUND")
        
        return vulns
    
    def _summarize_nuclei(self, vulns):
        if not vulns:
            self.rm.log("No vulnerabilities found by Nuclei", "INFO")
            return
        
        by_severity = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0, 'info': 0}
        for v in vulns:
            sev = v.get('severity', 'info')
            by_severity[sev] = by_severity.get(sev, 0) + 1
        
        print(f"""
{C.WHITE}Nuclei Summary:{C.END}
  Critical: {by_severity['critical']} | High: {by_severity['high']} | Medium: {by_severity['medium']} | Low: {by_severity['low']}
        """)
    
    def nmap_vuln_scan(self):
        if not self.ports:
            return
        
        self.rm.log("Running Nmap vulnerability scripts...", "INFO")
        
        ports_str = ','.join(map(str, self.ports[:50]))
        output = run_command(
            f"nmap -Pn -sV --script=vuln -p{ports_str} {self.target}",
            timeout=900
        )
        self.rm.save_file("nmap_vuln.txt", output, "vulns")
    
    def searchsploit_search(self):
        if not check_tool('searchsploit'):
            return
        
        self.rm.log("Searching Exploit-DB...", "INFO")
        
        output_all = ""
        searched = set()
        
        for port, info in self.services.items():
            service = info.get('service', '')
            version = info.get('version', '')
            
            if not service or service in ['tcpwrapped', 'unknown']:
                continue
            
            search_term = f"{service} {version.split()[0]}" if version else service
            search_term = search_term.strip()[:50]
            
            if search_term in searched:
                continue
            searched.add(search_term)
            
            result = run_command(f"searchsploit --color {search_term} 2>/dev/null", timeout=30)
            
            if "Exploits" in result and "No Results" not in result:
                output_all += f"\n{'='*60}\n{search_term}\n{'='*60}\n{result}\n"
                self.rm.log(f"Exploits found for: {search_term}", "FOUND")
        
        if output_all:
            self.rm.save_file("searchsploit.txt", output_all, "exploits")
    
    def _generate_report(self):
        vulns = self.rm.data['vulnerabilities']
        
        report = "### Vulnerability Scanning Results\n\n"
        
        if vulns:
            by_severity = {}
            for v in vulns:
                sev = v.get('severity', 'info')
                if sev not in by_severity:
                    by_severity[sev] = []
                by_severity[sev].append(v)
            
            for sev in ['critical', 'high', 'medium', 'low', 'info']:
                if sev in by_severity:
                    emoji = {'critical': '🔴', 'high': '🟠', 'medium': '🟡', 'low': '🔵', 'info': '⚪'}
                    report += f"\n#### {emoji.get(sev, '')} {sev.upper()} ({len(by_severity[sev])})\n\n"
                    for v in by_severity[sev][:10]:
                        report += f"- **{v['name']}** ({v.get('source', 'unknown')})\n"
        else:
            report += "No vulnerabilities found.\n"
        
        self.rm.append_report("Vulnerability Scanning Results", report)


# ═══════════════════════════════════════════════════════════════
# MAIN ENGINE
# ═══════════════════════════════════════════════════════════════
class EnumerationEngine:
    def __init__(self, target, output_dir="kunan_enum"):
        self.target = target
        self.output_dir = output_dir
        self.rm = None
        self.open_ports = []
        self.services = {}
    
    def banner(self):
        os.system('clear' if os.name != 'nt' else 'cls')
        
        print(f"""
{C.NAVY}╔══════════════════════════════════════════════════════════════════════════╗
║{C.END}                                                                          {C.NAVY}║
║{C.END}{C.RED}     ██╗  ██╗██╗   ██╗███╗   ██╗ █████╗ ███╗   ██╗    ████████╗          {C.NAVY}║
║{C.END}{C.RED}     ██║ ██╔╝██║   ██║████╗  ██║██╔══██╗████╗  ██║    ╚══██╔══╝          {C.NAVY}║
║{C.END}{C.CRIMSON}     █████╔╝ ██║   ██║██╔██╗ ██║███████║██╔██╗ ██║       ██║             {C.NAVY}║
║{C.END}{C.CRIMSON}     ██╔═██╗ ██║   ██║██║╚██╗██║██╔══██║██║╚██╗██║       ██║             {C.NAVY}║
║{C.END}{C.DARK_BLUE}     ██║  ██╗╚██████╔╝██║ ╚████║██║  ██║██║ ╚████║       ██║    ●        {C.NAVY}║
║{C.END}{C.DARK_BLUE}     ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝╚═╝  ╚═╝╚═╝  ╚═══╝       ╚═╝             {C.NAVY}║
║{C.END}                                                                          {C.NAVY}║
║{C.END}{C.WHITE}                  🔍 ULTIMATE ENUMERATION SUITE v{VERSION} 🔍                   {C.NAVY}║
║{C.END}                                                                          {C.NAVY}║
║{C.END}{C.GRAY}              "There is always only one truth!" - 真実はいつも一つ            {C.NAVY}║
║{C.END}                                                                          {C.NAVY}║
╚══════════════════════════════════════════════════════════════════════════╝{C.END}
        """)
    
    def run_full(self):
        self.banner()
        
        start_time = datetime.now()
        self.rm = ResultsManager(self.target, self.output_dir)
        
        print(f"\n{C.WHITE}┌────────────────────────────────────────────────────────────┐{C.END}")
        print(f"{C.WHITE}│{C.END}  {C.RED}Target:{C.END}    {self.target:<47}{C.WHITE}│{C.END}")
        print(f"{C.WHITE}│{C.END}  {C.RED}Output:{C.END}    {self.rm.base_dir:<47}{C.WHITE}│{C.END}")
        print(f"{C.WHITE}│{C.END}  {C.RED}Started:{C.END}   {start_time.strftime('%Y-%m-%d %H:%M:%S'):<47}{C.WHITE}│{C.END}")
        print(f"{C.WHITE}└────────────────────────────────────────────────────────────┘{C.END}\n")
        
        # 1. Firewall Detection & Bypass (أولاً لتحسين باقي الفحوصات)
        fw_detector = FirewallDetector(self.rm)
        fw_info = fw_detector.run_all()
        
        # 2. Port Scanning (مع مراعاة نتائج الـ Firewall)
        port_scanner = PortScanner(self.rm)
        self.open_ports = port_scanner.run_all()
        
        # دمج المنافذ المكتشفة عبر تجاوز الـ Firewall
        bypass_ports = fw_info.get('open_ports_after_bypass', [])
        if bypass_ports:
            for port in bypass_ports:
                if port not in self.open_ports:
                    self.open_ports.append(port)
                    self.rm.add_port(port, 'tcp', 'unknown', '', 'open (bypass)')
                    self.rm.log(f"Port {port} discovered via firewall bypass", "FOUND")
        
        self.services = self.rm.data.get('services', {})
        
        if not self.open_ports:
            self.rm.log("No open ports found.", "ERROR")
            return self.rm.finalize()
        
        # 3. Web Enumeration
        web_enum = WebEnumerator(self.rm, self.open_ports)
        web_enum.run_all()
        
        # 4. SMB Enumeration
        smb_enum = SMBEnumerator(self.rm, self.open_ports)
        smb_enum.run_all()
        
        # 5. DNS Enumeration
        dns_enum = DNSEnumerator(self.rm, self.open_ports)
        dns_enum.run_all()
        
        # 6. Service Enumeration
        svc_enum = ServiceEnumerator(self.rm, self.open_ports, self.services)
        svc_enum.run_all()
        
        # 7. Vulnerability Scanning
        vuln_scanner = VulnerabilityScanner(self.rm, self.open_ports, self.services)
        vuln_scanner.run_all()
        
        # إنهاء
        end_time = datetime.now()
        duration = end_time - start_time
        
        output_dir = self.rm.finalize()
        self._print_summary(duration)
        
        return output_dir
    
    def _print_summary(self, duration):
        data = self.rm.data
        
        tcp_count = len(data['ports']['tcp'])
        udp_count = len(data['ports']['udp'])
        vuln_count = len(data['vulnerabilities'])
        finding_count = len(data['findings'])
        
        vuln_severity = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
        for v in data['vulnerabilities']:
            sev = v.get('severity', 'info')
            if sev in vuln_severity:
                vuln_severity[sev] += 1
        
        fw_detected = data['firewall'].get('detected', False)
        fw_vendor = data['firewall'].get('vendor', 'Unknown')
        bypass_count = len([r for r in data['firewall'].get('bypass_results', []) if r.get('success')])
        
        print(f"""
{C.NAVY}╔══════════════════════════════════════════════════════════════════════════╗
║{C.END}{C.WHITE}                       ENUMERATION COMPLETE                                {C.NAVY}║
╚══════════════════════════════════════════════════════════════════════════╝{C.END}

{C.WHITE}╔════════════════════════════════════════════════════════════╗
║                    📊 FINAL SUMMARY                        ║
╠════════════════════════════════════════════════════════════╣{C.END}
{C.WHITE}║{C.END}  {C.RED}●{C.END} Target:           {C.WHITE}{self.target:<35}{C.WHITE}║{C.END}
{C.WHITE}║{C.END}  {C.RED}●{C.END} Duration:         {C.WHITE}{str(duration).split('.')[0]:<35}{C.WHITE}║{C.END}
{C.WHITE}║{C.END}  {C.RED}●{C.END} TCP Ports:        {C.WHITE}{tcp_count:<35}{C.WHITE}║{C.END}
{C.WHITE}║{C.END}  {C.RED}●{C.END} UDP Ports:        {C.WHITE}{udp_count:<35}{C.WHITE}║{C.END}
{C.WHITE}║{C.END}  {C.RED}●{C.END} Vulnerabilities:  {C.WHITE}{vuln_count:<35}{C.WHITE}║{C.END}
{C.WHITE}║{C.END}  {C.RED}●{C.END} Firewall:         {C.WHITE}{('YES - ' + fw_vendor if fw_detected else 'Not Detected'):<35}{C.WHITE}║{C.END}
{C.WHITE}║{C.END}  {C.RED}●{C.END} Bypasses:         {C.WHITE}{bypass_count:<35}{C.WHITE}║{C.END}
{C.WHITE}╠════════════════════════════════════════════════════════════╣{C.END}
{C.WHITE}║{C.END}  {C.RED}🔴 Critical:{C.END} {vuln_severity['critical']:<3}  {C.ORANGE}🟠 High:{C.END} {vuln_severity['high']:<3}  {C.YELLOW}🟡 Medium:{C.END} {vuln_severity['medium']:<3}  {C.CYAN}🔵 Low:{C.END} {vuln_severity['low']:<3}  {C.WHITE}║{C.END}
{C.WHITE}╚════════════════════════════════════════════════════════════╝{C.END}

{C.WHITE}Results:{C.END} {C.CYAN}{self.rm.base_dir}{C.END}

{C.RED}───────────────────────────────────────────────────────────────{C.END}
{C.GRAY}                "There is always only one truth!"{C.END}
{C.RED}───────────────────────────────────────────────────────────────{C.END}
        """)


# ═══════════════════════════════════════════════════════════════
# INTERACTIVE MODE
# ═══════════════════════════════════════════════════════════════
def interactive_mode():
    os.system('clear' if os.name != 'nt' else 'cls')
    
    print(f"""
{C.NAVY}╔══════════════════════════════════════════════════════════════╗
║{C.END}{C.WHITE}                    KUNAN T. ENUMERATION                       {C.NAVY}║
║{C.END}{C.GRAY}                      Interactive Mode                          {C.NAVY}║
╚══════════════════════════════════════════════════════════════╝{C.END}

  {C.RED}[1]{C.END}  🔍  Full Enumeration (All checks)
  {C.RED}[2]{C.END}  📡  Port Scan Only
  {C.RED}[3]{C.END}  🌐  Web Enumeration Only  
  {C.RED}[4]{C.END}  📁  SMB Enumeration Only
  {C.RED}[5]{C.END}  🌍  DNS Enumeration Only
  {C.RED}[6]{C.END}  💥  Vulnerability Scan Only
  {C.RED}[7]{C.END}  🔥  Firewall Detection & Bypass Only
  
  {C.GRAY}[0]{C.END}  Exit
    """)
    
    choice = input(f"{C.RED}kunan>{C.END} ").strip()
    
    if choice == '0' or not choice:
        print("\nGoodbye!")
        sys.exit(0)
    
    target = input(f"\n{C.WHITE}Target (IP/Domain):{C.END} ").strip()
    if not target:
        print_error("No target specified")
        return
    
    output_dir = input(f"{C.WHITE}Output directory [kunan_enum]:{C.END} ").strip() or "kunan_enum"
    
    rm = ResultsManager(target, output_dir)
    
    if choice == '1':
        engine = EnumerationEngine(target, output_dir)
        engine.run_full()
    
    elif choice == '2':
        scanner = PortScanner(rm)
        scanner.run_all()
        rm.finalize()
        print_success(f"Results saved to: {rm.base_dir}")
    
    elif choice == '3':
        scanner = PortScanner(rm)
        ports = scanner.run_all()
        web = WebEnumerator(rm, ports)
        web.run_all()
        rm.finalize()
        print_success(f"Results saved to: {rm.base_dir}")
    
    elif choice == '4':
        smb = SMBEnumerator(rm, [139, 445])
        smb.run_all()
        rm.finalize()
        print_success(f"Results saved to: {rm.base_dir}")
    
    elif choice == '5':
        dns = DNSEnumerator(rm, [53])
        dns.run_all()
        rm.finalize()
        print_success(f"Results saved to: {rm.base_dir}")
    
    elif choice == '6':
        scanner = PortScanner(rm)
        ports = scanner.run_all()
        services = rm.data.get('services', {})
        vuln = VulnerabilityScanner(rm, ports, services)
        vuln.run_all()
        rm.finalize()
        print_success(f"Results saved to: {rm.base_dir}")
    
    elif choice == '7':
        fw = FirewallDetector(rm)
        fw.run_all()
        rm.finalize()
        print_success(f"Results saved to: {rm.base_dir}")


# ═══════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════
def main():
    parser = argparse.ArgumentParser(
        description="Kunan T. - Ultimate Enumeration Suite",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
Examples:
  %(prog)s -t 10.10.10.100              # Full enumeration
  %(prog)s -t 10.10.10.100 --firewall   # Firewall detection & bypass only
  %(prog)s -t 10.10.10.100 --ports      # Port scan only
  %(prog)s -t 10.10.10.100 --web        # Web enumeration only
  %(prog)s -t 10.10.10.100 --vuln       # Vulnerability scan only
  %(prog)s -i                           # Interactive mode

Author: {AUTHOR}
Version: {VERSION}
        """
    )
    
    parser.add_argument("-t", "--target", help="Target IP or domain")
    parser.add_argument("-o", "--output", default="kunan_enum", help="Output directory")
    parser.add_argument("-i", "--interactive", action="store_true", help="Interactive mode")
    parser.add_argument("--ports", action="store_true", help="Port scan only")
    parser.add_argument("--web", action="store_true", help="Web enumeration only")
    parser.add_argument("--smb", action="store_true", help="SMB enumeration only")
    parser.add_argument("--dns", action="store_true", help="DNS enumeration only")
    parser.add_argument("--vuln", action="store_true", help="Vulnerability scan only")
    parser.add_argument("--firewall", action="store_true", help="Firewall detection & bypass only")
    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose output")
    
    args = parser.parse_args()
    
    if os.geteuid() != 0:
        print_error("This script requires root privileges")
        print_info(f"Run: sudo python3 {sys.argv[0]}")
        sys.exit(1)
    
    check_all_tools()
    
    if args.interactive or not args.target:
        interactive_mode()
        return
    
    rm = ResultsManager(args.target, args.output)
    engine = EnumerationEngine(args.target, args.output)
    engine.banner()
    engine.rm = rm
    
    if args.firewall:
        fw = FirewallDetector(rm)
        fw.run_all()
        rm.finalize()
        print_success(f"Results saved to: {rm.base_dir}")
    
    elif args.ports:
        scanner = PortScanner(rm)
        scanner.run_all()
        rm.finalize()
        print_success(f"Results saved to: {rm.base_dir}")
    
    elif args.web:
        scanner = PortScanner(rm)
        ports = scanner.run_all()
        web = WebEnumerator(rm, ports)
        web.run_all()
        rm.finalize()
        print_success(f"Results saved to: {rm.base_dir}")
    
    elif args.smb:
        smb = SMBEnumerator(rm, [139, 445])
        smb.run_all()
        rm.finalize()
        print_success(f"Results saved to: {rm.base_dir}")
    
    elif args.dns:
        dns = DNSEnumerator(rm, [53])
        dns.run_all()
        rm.finalize()
        print_success(f"Results saved to: {rm.base_dir}")
    
    elif args.vuln:
        scanner = PortScanner(rm)
        ports = scanner.run_all()
        services = rm.data.get('services', {})
        vuln = VulnerabilityScanner(rm, ports, services)
        vuln.run_all()
        rm.finalize()
        print_success(f"Results saved to: {rm.base_dir}")
    
    else:
        engine.run_full()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{C.YELLOW}[!] Interrupted by user{C.END}")
        sys.exit(0)
    except Exception as e:
        print_error(f"Fatal error: {e}")
        sys.exit(1)
```