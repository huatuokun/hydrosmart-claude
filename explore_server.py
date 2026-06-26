# -*- coding: utf-8 -*-
import paramiko
import sys
import os

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8')

HOST = '182.92.31.254'
USER = 'root'
PASS = 'YHkj1227'

def ssh_exec(ssh, cmd, timeout=30):
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
    out = stdout.read().decode('utf-8', errors='replace')
    err = stderr.read().decode('utf-8', errors='replace')
    return out.strip(), err.strip()

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, username=USER, password=PASS, timeout=10)

# Explore server structure
print("=== /data/ ===")
out, _ = ssh_exec(ssh, 'ls -la /data/ 2>/dev/null')
print(out)

print("\n=== /data/dadai-hydrosmart exists? ===")
out, _ = ssh_exec(ssh, 'ls /data/dadai-hydrosmart/ 2>/dev/null || echo NOT_FOUND')
print(out[:500])

print("\n=== pm2 ls ===")
out, _ = ssh_exec(ssh, 'pm2 ls 2>/dev/null')
print(out[:500])

print("\n=== nginx sites ===")
out, _ = ssh_exec(ssh, 'nginx -T 2>/dev/null | grep -E "root|proxy_pass|location" | head -20')
print(out)

print("\n=== Java jar ===")
out, _ = ssh_exec(ssh, 'ls -la /data/*.jar 2>/dev/null')
print(out)

print("\n=== Frontend dirs ===")
out, _ = ssh_exec(ssh, 'ls -la /data/water_forest_admin/index.html 2>/dev/null; ls -la /data/dist/index.html 2>/dev/null; ls -la /data/admin-web/ 2>/dev/null')
print(out)

ssh.close()
