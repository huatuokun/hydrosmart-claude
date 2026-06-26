# -*- coding: utf-8 -*-
import paramiko, os, sys
os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8')

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('182.92.31.254', username='root', password='YHkj1227', timeout=10)

def run_sql(sql):
    stdin, stdout, stderr = ssh.exec_command(f'mysql -u he -phe2026 water -e "{sql}" 2>/dev/null', timeout=10)
    return stdout.read().decode('utf-8', errors='replace').strip(), stderr.read().decode('utf-8', errors='replace').strip()

# Step 1: Insert all menus for role_id=1 (admin)
print("=== Inserting role-menu mappings for admin (role_id=1) ===")
sql = """
INSERT INTO sys_role_menu (role_id, menu_id)
SELECT 1, id FROM sys_menu
WHERE id NOT IN (SELECT menu_id FROM sys_role_menu WHERE role_id = 1);
"""
out, err = run_sql(sql)
print(f"Result: {out or 'OK'}")

# Step 2: Also fix role_key in sys_role
print("\n=== Fixing role_key in sys_role ===")
out, err = run_sql("UPDATE sys_role SET role_key = 'admin' WHERE id = 1 AND (role_key IS NULL OR role_key = '');")
print(f"Update role 1: {out or 'OK'}")
out, err = run_sql("UPDATE sys_role SET role_key = 'operator' WHERE id = 2 AND (role_key IS NULL OR role_key = '');")
print(f"Update role 2: {out or 'OK'}")

# Step 3: Verify
print("\n=== Verification ===")
out, _ = run_sql("SELECT COUNT(*) as cnt FROM sys_role_menu WHERE role_id = 1")
print(f"Admin menu count: {out}")

out, _ = run_sql("SELECT id, role_key, role_name FROM sys_role")
print(f"Roles: {out}")

# Step 4: Test login API
print("\n=== Testing login API ===")
import json
stdin, stdout, stderr = ssh.exec_command(
    'curl -s http://127.0.0.1:8091/admin-api/auth/login -X POST -H "Content-Type: application/json" -d \'{"username":"admin","password":"admin123"}\' 2>/dev/null',
    timeout=10
)
resp = json.loads(stdout.read().decode('utf-8', errors='replace').strip())
print(f"Login code: {resp.get('code')}")
print(f"Permissions count: {len(resp.get('data', {}).get('permissions', []))}")
print(f"First 5 perms: {resp.get('data', {}).get('permissions', [])[:5]}")

# Test menu tree
token = resp.get('data', {}).get('token', '')
stdin, stdout, stderr = ssh.exec_command(
    f'curl -s http://127.0.0.1:8091/admin-api/menus/user-tree -H "Authorization: Bearer {token}" 2>/dev/null',
    timeout=10
)
menu_resp = json.loads(stdout.read().decode('utf-8', errors='replace').strip())
print(f"Menu tree count: {len(menu_resp.get('data', []))}")
if menu_resp.get('data'):
    for m in menu_resp['data'][:3]:
        print(f"  - {m.get('menuName')} ({len(m.get('children', []))} children)")

ssh.close()
