# -*- coding: utf-8 -*-
import paramiko
import os, sys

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

# Check env file
print("=== sinodata-manage.env ===")
out, _ = ssh_exec(ssh, 'cat /data/sinodata-manage.env 2>/dev/null')
print(out)

# Test login with correct credentials
print("\n=== Test login (admin/hydrosmart2026) ===")
out, _ = ssh_exec(ssh, 'curl -s http://127.0.0.1:8091/admin-api/auth/login -X POST -H "Content-Type: application/json" -d \'{"username":"admin","password":"hydrosmart2026"}\' 2>/dev/null')
print(out[:500])

# Test frontend
print("\n=== Test frontend ===")
out, _ = ssh_exec(ssh, 'curl -s -o /dev/null -w "HTTP %{http_code}" http://127.0.0.1/admin/')
print("HTTP: %s" % out)

# Check PM2 java-backend startup args
print("\n=== PM2 startup args ===")
out, _ = ssh_exec(ssh, 'pm2 describe java-backend 2>/dev/null | grep -E "script|args|env" | head -10')
print(out)

ssh.close()
