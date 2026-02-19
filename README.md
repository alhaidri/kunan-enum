# README.md
cat > README.md << 'EOF'
<div align="center">

# 🔍 KUNAN T. - ULTIMATE ENUMERATION SUITE v3.0

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python)
![Platform](https://img.shields.io/badge/Platform-Linux-orange?style=for-the-badge&logo=linux)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)
![Version](https://img.shields.io/badge/Version-3.0-red?style=for-the-badge)

**"There is always only one truth!" — 真実はいつも一つ**

</div>

---

## ⚠️ Legal Disclaimer

> This tool is for **AUTHORIZED** penetration testing **ONLY**.
> Using it against systems without explicit permission is **ILLEGAL**.

---

## ✨ Features

| Feature | Details |
|---------|---------|
| 🔍 Port Scanning | Quick + Full TCP/UDP + OS Detection |
| 🔥 Firewall Detection | wafw00f + Nmap + Behavioral Analysis |
| 🛡️ Firewall Bypass | 8 Bypass Techniques (MTU, Decoy, Fragmentation...) |
| 🌐 Web Enumeration | Gobuster + Nikto + WPScan + SSL |
| 📁 SMB Enumeration | Shares + Users + Vulnerabilities |
| 🌍 DNS Enumeration | Records + Zone Transfer + Subdomains |
| 🔧 Service Enumeration | FTP, SSH, SMTP, SNMP, LDAP, DBs |
| 💥 Vuln Scanning | Nuclei + Nmap Scripts + SearchSploit |
| 📊 Auto Reports | Markdown + JSON + Log |

---

## 🔥 Firewall Detection & Bypass

### Detection Methods
- **wafw00f** - WAF fingerprinting
- **Nmap ACK/Window Scan** - Stateful firewall detection
- **HTTP Response Analysis** - WAF signature matching (15+ vendors)
- **Behavioral Analysis** - TTL, Rate Limiting, RST behavior
- **Network Analysis** - Traceroute, hping3

### Bypass Techniques
| # | Technique | Description |
|---|-----------|-------------|
| 1 | MTU Manipulation | Fragmented packets (--mtu 8) |
| 2 | Decoy Scanning | Hide real IP with fake IPs |
| 3 | Source Port Bypass | Use trusted ports (53,80,443) |
| 4 | Packet Fragmentation | -f and -ff flags |
| 5 | Idle/Zombie Scan | Scan via intermediate host |
| 6 | HTTP Header Bypass | X-Forwarded-For, Encoding tricks |
| 7 | Timing Evasion | T1 paranoid, scan-delay |
| 8 | Protocol Bypass | NULL, FIN, XMAS, IPv6, SCTP |

---

## 📦 Installation

```bash
# Clone
git clone https://github.com/YOUR_USERNAME/kunan-enum.git
cd kunan-enum
chmod +x kunan_enum.py

# Install tools
sudo apt update
sudo apt install -y nmap curl wget gobuster dirb nikto whatweb
sudo apt install -y wpscan sslscan enum4linux smbclient smbmap
sudo apt install -y dnsutils snmp ldap-utils exploitdb hydra
pip3 install wafw00f sublist3r

# Nuclei (optional)
go install github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest