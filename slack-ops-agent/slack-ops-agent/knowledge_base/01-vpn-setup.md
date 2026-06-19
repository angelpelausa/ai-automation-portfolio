# VPN Setup Guide

## Overview

Our company uses OpenVPN for secure remote access to internal resources. This guide covers setup on Mac, Windows, and Linux.

**Server Details:**
- VPN Server: `vpn.company.com`
- Protocol: OpenVPN (UDP 1194)
- Authentication: Certificate-based + username/password
- Support: it-support@company.com

---

## Mac Setup

### Prerequisites
- macOS 10.14 or later
- Administrator access
- OpenVPN client installed

### Installation Steps

1. **Install Homebrew** (if not already installed):
   ```
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   ```

2. **Install OpenVPN client**:
   ```
   brew install openvpn
   ```

3. **Download your VPN configuration file**:
   - Visit: https://vpn.company.com/user-portal
   - Log in with your company email
   - Download your `.ovpn` configuration file

4. **Place the config file**:
   ```
   mkdir -p ~/.openvpn
   cp ~/Downloads/yourname.ovpn ~/.openvpn/
   ```

5. **Connect to VPN**:
   ```
   sudo openvpn --config ~/.openvpn/yourname.ovpn
   ```

6. **Enter your credentials when prompted**:
   - Username: your company email
   - Password: your company password

### Verify Connection

Open Terminal and run:
```
curl https://internal.company.com
```

If you get a response (not "Connection refused"), you're connected.

---

## Windows Setup

### Prerequisites
- Windows 10 or later
- Administrator access
- OpenVPN GUI installed

### Installation Steps

1. **Download OpenVPN GUI**:
   - Visit: https://openvpn.net/download-open-vpn/
   - Download the latest Windows installer
   - Run the installer as Administrator
   - Accept defaults and click Install

2. **Download your VPN configuration**:
   - Visit: https://vpn.company.com/user-portal
   - Log in with your company email
   - Download your `.ovpn` file

3. **Place the config file**:
   - Open File Explorer
   - Navigate to: `C:\Users\YourUsername\OpenVPN\config`
   - Paste your downloaded `.ovpn` file here

4. **Connect**:
   - Right-click the OpenVPN GUI icon in system tray
   - Select your configuration file
   - Click "Connect"
   - Enter your company email and password

5. **Verify Connection**:
   - Open Command Prompt
   - Run: `ping internal.company.com`
   - If you get responses, you're connected

### Troubleshooting Windows

**"TAP-Windows adapter not found":**
- Reinstall OpenVPN and ensure "TAP Windows driver" is selected during installation

**"Auth failed":**
- Verify your credentials are correct
- Reset your password if needed (see Password Reset Procedure)

---

## Linux Setup

### Prerequisites
- Linux (Ubuntu/Debian/CentOS)
- sudo access
- Terminal familiarity

### Installation Steps

1. **Install OpenVPN**:
   ```
   # Ubuntu/Debian:
   sudo apt-get update
   sudo apt-get install openvpn openvpn-systemd-resolved
   
   # CentOS/RHEL:
   sudo yum install openvpn
   ```

2. **Download your VPN configuration**:
   ```
   # Visit https://vpn.company.com/user-portal and download your .ovpn file
   # Or use wget if you have a direct download link:
   wget https://vpn.company.com/download/yourname.ovpn
   ```

3. **Place the config file**:
   ```
   sudo mkdir -p /etc/openvpn/client
   sudo cp ~/Downloads/yourname.ovpn /etc/openvpn/client/
   sudo chmod 600 /etc/openvpn/client/yourname.ovpn
   ```

4. **Create credentials file** (optional, to avoid typing each time):
   ```
   echo "yourcompanyemail@company.com" > /tmp/vpn-creds.txt
   echo "yourpassword" >> /tmp/vpn-creds.txt
   sudo mv /tmp/vpn-creds.txt /etc/openvpn/client/creds.txt
   sudo chmod 600 /etc/openvpn/client/creds.txt
   ```

5. **Edit the config file to reference credentials**:
   ```
   sudo nano /etc/openvpn/client/yourname.ovpn
   ```
   Add this line near the top:
   ```
   auth-user-pass /etc/openvpn/client/creds.txt
   ```

6. **Start the VPN**:
   ```
   sudo openvpn --config /etc/openvpn/client/yourname.ovpn
   ```

   Or to run in background:
   ```
   sudo systemctl start openvpn-client@yourname
   sudo systemctl enable openvpn-client@yourname  # auto-start on boot
   ```

7. **Verify Connection**:
   ```
   curl https://internal.company.com
   ```

---

## Common Issues & Solutions

### "Connection Timeout"
- Verify VPN server is running: `ping vpn.company.com`
- Check firewall isn't blocking UDP port 1194
- Try TCP mode: edit config and change `proto udp` to `proto tcp`

### "Credentials Rejected"
- Verify your company email and password are correct
- Reset your password if needed
- Check if your account is locked (see Password Reset section)

### "Can't Access Internal Sites After Connecting"
- Run `ipconfig` (Windows) or `ifconfig` (Mac/Linux) to verify VPN IP is assigned
- Check if your firewall is blocking the VPN interface
- Contact IT Support: it-support@company.com

### "Slow Connection Speed"
- Try connecting to a different VPN server location (if available)
- Close bandwidth-heavy applications
- Check your internet connection speed

---

## Security Best Practices

1. **Never share your `.ovpn` file** — it contains your authentication certificates
2. **Always disconnect when not in use** — prevents unauthorized access to internal resources
3. **Keep your company password strong** — at least 12 characters with mixed case, numbers, symbols
4. **Use on trusted networks only** — avoid public WiFi if handling sensitive data
5. **Keep OpenVPN client updated** — security patches are released regularly

---

## Getting Help

**VPN Issues:**
- Email: it-support@company.com
- Phone: ext. 5555
- Hours: 8 AM – 6 PM EST, Monday–Friday

**Reset Your VPN Configuration:**
- Visit: https://vpn.company.com/reset-config
- Download a fresh `.ovpn` file

---

**Last Updated:** June 2025
**Version:** 2.0
