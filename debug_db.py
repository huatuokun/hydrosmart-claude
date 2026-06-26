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

# Check current state
print("=== sys_role_menu for role_id=1 ===")
out = run_sql("SELECT role_id, menu_id FROM sys_role_menu WHERE role_id = 1 LIMIT 10")
print(out if out else "EMPTY")

print("\n=== sys_role_menu total by role ===")
out = run_sql("SELECT role_id, COUNT(*) as cnt FROM sys_role_menu GROUP BY role_id")
print(out)

# Try direct insert
print("\n=== Direct insert test ===")
out = run_sql("INSERT INTO sys_role_menu (role_id, menu_id) VALUES (1, 1)")
print(f"Insert result: {out or 'OK'}")

# Immediately verify
out = run_sql("SELECT role_id, menu_id FROM sys_role_menu WHERE role_id = 1")
print(f"After insert: {out}")

# Check if there's a trigger or constraint
print("\n=== Table structure ===")
out = run_sql("DESCRIBE sys_role_menu")
print(out)

ssh.close()
