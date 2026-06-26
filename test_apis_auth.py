# -*- coding: utf-8 -*-
import paramiko, os, sys, json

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

# Step 1: Login to get token
print("=== Step 1: Login ===")
out, _ = ssh_exec(ssh, '''curl -s http://127.0.0.1:8091/admin-api/auth/login -X POST -H "Content-Type: application/json" -d '{"username":"admin","password":"hydrosmart2026"}' 2>/dev/null''')
print(out[:300])

# Parse token
try:
    data = json.loads(out)
    token = data.get('data', {}).get('token', '')
    if not token:
        print("No token in response!")
        ssh.close()
        sys.exit(1)
    print("Token: %s..." % token[:30])
except:
    print("Failed to parse login response")
    ssh.close()
    sys.exit(1)

# Step 2: Test APIs with token
apis = [
    '/admin-api/data/water',
    '/admin-api/data/rainfall',
    '/admin-api/data/warning',
    '/admin-api/device/rain-points',
    '/admin-api/device/gate-units',
    '/admin-api/agent-ops/prompts',
    '/admin-api/agent-ops/tools',
    '/admin-api/dispatch/daily-reports',
    '/admin-api/process/admissions',
    '/admin-api/process/closed-loop',
    '/admin-api/system/service-monitor',
    '/admin-api/overview/alarms',
]

print("\n=== Step 2: Test APIs with token ===")
for api in apis:
    cmd = 'curl -s http://127.0.0.1:8091%s -H "Authorization: Bearer %s" 2>/dev/null | head -c 200' % (api, token)
    out, _ = ssh_exec(ssh, cmd)
    try:
        resp = json.loads(out) if out else {}
        code = resp.get('code', '?')
        data = resp.get('data', {})
        if isinstance(data, dict):
            items = data.get('list', data.get('records', data.get('items', [])))
            count = len(items) if isinstance(items, list) else '?'
        elif isinstance(data, list):
            count = len(data)
        else:
            count = '?'
        print("%s -> code=%s, items=%s" % (api, code, count))
    except:
        print("%s -> %s" % (api, out[:80]))

ssh.close()
