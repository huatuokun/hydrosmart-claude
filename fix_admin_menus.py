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

# Check which menus admin is missing
print("=== Admin missing menus ===")
out = run_sql("SELECT m.id, m.menu_name FROM sys_menu m WHERE m.id NOT IN (SELECT menu_id FROM sys_role_menu WHERE role_key = 'admin') ORDER BY m.id")
print(out)

# Insert missing ones
print("\n=== Inserting missing menus ===")
out = run_sql("SELECT id FROM sys_menu WHERE id NOT IN (SELECT menu_id FROM sys_role_menu WHERE role_key = 'admin') ORDER BY id")
missing_ids = [x.strip() for x in out.split('\n') if x.strip() and x.strip() != 'id']
print(f"Missing: {len(missing_ids)} menus")

if missing_ids:
    values = ', '.join([f"(1, {mid}, 'admin')" for mid in missing_ids])
    sql = f"INSERT INTO sys_role_menu (role_id, menu_id, role_key) VALUES {values}"
    out = run_sql(sql)
    print(f"Insert: {out or 'OK'}")

# Verify total
out = run_sql("SELECT COUNT(*) FROM sys_role_menu WHERE role_key = 'admin'")
print(f"\nTotal admin menus: {out}")

# Test API
import json
stdin, stdout, stderr = ssh.exec_command(
    'curl -s http://127.0.0.1:8091/admin-api/auth/login -X POST -H "Content-Type: application/json" -d \'{"username":"admin","password":"admin123"}\'',
    timeout=10
)
try:
    resp = json.loads(stdout.read().decode('utf-8', errors='replace').strip())
    token = resp['data']['token']
    stdin, stdout, stderr = ssh.exec_command(
        f'curl -s http://127.0.0.1:8091/admin-api/menus/user-tree -H "Authorization: Bearer {token}"',
        timeout=10
    )
    menu_resp = json.loads(stdout.read().decode('utf-8', errors='replace').strip())
    print(f"\nMenu groups: {len(menu_resp.get('data', []))}")
    for m in menu_resp.get('data', []):
        print(f"  {m.get('menuName')} ({len(m.get('children',[]))} children)")
except Exception as e:
    print(f"API test failed (backend may be local): {e}")

ssh.close()
