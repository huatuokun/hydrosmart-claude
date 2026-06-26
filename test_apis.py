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

# Test backend APIs
apis = [
    '/admin-api/data/water',
    '/admin-api/data/rainfall',
    '/admin-api/device/rain-points',
    '/admin-api/device/gate-units',
    '/admin-api/device/collectors',
    '/admin-api/agent-ops/prompts',
    '/admin-api/agent-ops/tools',
    '/admin-api/agent-ops/quick-commands',
    '/admin-api/dispatch/daily-reports',
    '/admin-api/dispatch/reviews',
    '/admin-api/process/admissions',
    '/admin-api/process/closed-loop',
    '/admin-api/system/service-monitor',
    '/admin-api/system/security-audit',
    '/admin-api/overview/alarms',
    '/admin-api/overview/health',
]

print("=== Backend API Test ===")
for api in apis:
    out, err = ssh_exec(ssh, 'curl -s -o /dev/null -w "%%{http_code}" http://127.0.0.1:8091%s 2>/dev/null' % api)
    status = out.strip()
    if status == '200':
        out2, _ = ssh_exec(ssh, 'curl -s http://127.0.0.1:8091%s 2>/dev/null | head -c 100' % api)
        print("%s -> %s | %s" % (api, status, out2[:80]))
    else:
        print("%s -> %s" % (api, status))

ssh.close()
