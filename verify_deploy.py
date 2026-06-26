# -*- coding: utf-8 -*-
import paramiko, os, sys, json

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8')

def ssh_exec(ssh, cmd, timeout=30):
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
    return stdout.read().decode('utf-8', errors='replace').strip()

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('182.92.31.254', username='root', password='YHkj1227', timeout=10)

# Login and get token
print("=== Login test ===")
login_resp = ssh_exec(ssh, '''curl -s http://127.0.0.1:8091/admin-api/auth/login -X POST -H "Content-Type: application/json" -d '{"username":"admin","password":"hydrosmart2026"}' ''')
try:
    data = json.loads(login_resp)
    token = data['data']['token']
    role = data['data']['role']
    print("Login: code=%s, role=%s, token=%s..." % (data['code'], role, token[:20]))
except Exception as e:
    print("Login failed: %s" % e)
    print(login_resp[:200])
    ssh.close()
    sys.exit(1)

# Get profile with menu tree
print("\n=== Profile test ===")
profile_resp = ssh_exec(ssh, 'curl -s http://127.0.0.1:8091/admin-api/auth/profile -H "Authorization: Bearer %s"' % token)
try:
    prof = json.loads(profile_resp)
    d = prof.get('data', {})
    menu_len = len(d.get('menuTree', []))
    perms_len = len(d.get('buttonPermissions', []))
    scope = d.get('dataScope', {})
    print("Profile: menuTree=%d groups, buttonPerms=%d, dataScope=%s" % (menu_len, perms_len, scope))
    # Print first menu group titles
    for m in d.get('menuTree', [])[:3]:
        print("  - %s (%d children)" % (m.get('title'), len(m.get('children', []))))
except Exception as e:
    print("Profile failed: %s" % e)

# Test DB user login (leader)
print("\n=== DB user login test ===")
leader_resp = ssh_exec(ssh, '''curl -s http://127.0.0.1:8091/admin-api/auth/login -X POST -H "Content-Type: application/json" -d '{"username":"leader","password":"123456"}' ''')
try:
    ldata = json.loads(leader_resp)
    print("Leader login: code=%s, role=%s" % (ldata.get('code'), ldata.get('data', {}).get('role')))
except:
    print("Leader login response: %s" % leader_resp[:200])

# Check frontend dist hash
print("\n=== Frontend dist check ===")
out = ssh_exec(ssh, 'md5sum /data/water_forest_admin/js/app.*.js 2>/dev/null')
print("Server app.js: %s" % out)

# Check local dist hash
import hashlib
local_hash = hashlib.md5(open(r'C:\Users\Administrator\Documents\智能体\dadai-hydrosmart\admin-web\dist\js\app.33481ecc.js', 'rb').read()).hexdigest()
print("Local app.js: %s" % local_hash)

ssh.close()
