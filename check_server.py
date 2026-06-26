# -*- coding: utf-8 -*-
import paramiko
import os, sys, time

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8')

HOST = '182.92.31.254'
USER = 'root'
PASS = 'YHkj1227'

def ssh_exec(ssh, cmd, timeout=30):
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
    return stdout.read().decode('utf-8', errors='replace').strip(), stderr.read().decode('utf-8', errors='replace').strip()

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, username=USER, password=PASS, timeout=10)

# Check nginx config for /admin/
print("=== Nginx admin config ===")
out, _ = ssh_exec(ssh, 'nginx -T 2>/dev/null | grep -A5 -B1 "location /admin"')
print(out)

# Check /data/dist structure
print("\n=== /data/dist/ contents ===")
out, _ = ssh_exec(ssh, 'ls -la /data/dist/ 2>/dev/null')
print(out)

# Check if admin/ subdirectory exists
print("\n=== /data/dist/admin/ contents ===")
out, _ = ssh_exec(ssh, 'ls -la /data/dist/admin/ 2>/dev/null || echo "NO admin/ subdir"')
print(out)

# Check backend logs
print("\n=== PM2 java-backend logs ===")
out, _ = ssh_exec(ssh, 'pm2 logs java-backend --lines 15 --nostream 2>&1')
print(out[:500])

# Check if backend is running
print("\n=== PM2 status ===")
out, _ = ssh_exec(ssh, 'pm2 ls 2>&1 | grep java')
print(out)

# Test backend directly
print("\n=== Test backend ===")
out, _ = ssh_exec(ssh, 'curl -s http://127.0.0.1:8091/admin-api/auth/login -X POST -H "Content-Type: application/json" -d \'{"username":"wangzy","password":"123456"}\' 2>/dev/null | head -c 500')
print("Login: %s" % out)

ssh.close()
