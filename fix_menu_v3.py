# -*- coding: utf-8 -*-
import paramiko, os, sys
os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8')

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('182.92.31.254', username='root', password='YHkj1227', timeout=10)

def run_sql(sql):
    cmd = f"mysql -u he -phe2026 water -e \"{sql}\" 2>&1"
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=15)
    return stdout.read().decode('utf-8', errors='replace').strip()

# Insert admin role-menu mappings with role_key
print("=== Inserting admin role-menu mappings ===")
out = run_sql("SELECT id FROM sys_menu ORDER BY id")
menu_ids = [x.strip() for x in out.split('\n') if x.strip() and x.strip() != 'id']
print(f"Total menus: {len(menu_ids)}")

# Insert in batches with role_key='admin'
for i in range(0, len(menu_ids), 10):
    batch = menu_ids[i:i+10]
    values = ', '.join([f"(1, {mid}, 'admin')" for mid in batch])
    sql = f"INSERT INTO sys_role_menu (role_id, menu_id, role_key) VALUES {values}"
    out = run_sql(sql)
    if 'ERROR' in out:
        print(f"Batch {i//10+1} error: {out[:100]}")
    else:
        print(f"Batch {i//10+1}: inserted {len(batch)} rows")

# Verify
print("\n=== Verification ===")
out = run_sql("SELECT role_key, COUNT(*) as cnt FROM sys_role_menu GROUP BY role_key")
print(f"By role_key: {out}")

# Test API
print("\n=== Test login API ===")
import json
stdin, stdout, stderr = ssh.exec_command(
    'curl -s http://127.0.0.1:8091/admin-api/auth/login -X POST -H "Content-Type: application/json" -d \'{"username":"admin","password":"admin123"}\'',
    timeout=10
)
resp = json.loads(stdout.read().decode('utf-8', errors='replace').strip())
print(f"Permissions: {len(resp.get('data',{}).get('permissions',[]))}")

token = resp['data']['token']
stdin, stdout, stderr = ssh.exec_command(
    f'curl -s http://127.0.0.1:8091/admin-api/menus/user-tree -H "Authorization: Bearer {token}"',
    timeout=10
)
menu_resp = json.loads(stdout.read().decode('utf-8', errors='replace').strip())
print(f"Menu tree: {len(menu_resp.get('data',[]))} groups")
for m in menu_resp.get('data', [])[:3]:
    print(f"  - {m.get('menuName')} ({len(m.get('children',[]))} children)")

ssh.close()
