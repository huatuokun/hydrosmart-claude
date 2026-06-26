# -*- coding: utf-8 -*-
import paramiko, os, sys, re
os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8')

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('182.92.31.254', username='root', password='YHkj1227', timeout=10)

def run_sql(sql):
    cmd = f'mysql -u he -phe2026 water 2>/dev/null -e "{sql}"'
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=15)
    out = stdout.read().decode('utf-8', errors='replace').strip()
    # Filter out MySQL warnings
    lines = [l for l in out.split('\n') if not l.startswith('mysql:')]
    return '\n'.join(lines)

# Get ALL menu IDs
print("=== Getting all menu IDs ===")
out = run_sql("SELECT id FROM sys_menu ORDER BY id")
all_ids = [x.strip() for x in out.split('\n') if x.strip() and x.strip() != 'id']
print(f"Total menus: {len(all_ids)}")

# Get existing admin mappings
out = run_sql("SELECT menu_id FROM sys_role_menu WHERE role_key = 'admin'")
existing = set(x.strip() for x in out.split('\n') if x.strip() and x.strip() != 'menu_id')
print(f"Existing admin mappings: {len(existing)}")

# Find missing
missing = [mid for mid in all_ids if mid not in existing]
print(f"Missing: {len(missing)}")

if missing:
    # Insert one by one to avoid batch issues
    success = 0
    for mid in missing:
        out = run_sql(f"INSERT INTO sys_role_menu (role_id, menu_id, role_key) VALUES (1, {mid}, 'admin')")
        if 'ERROR' not in out:
            success += 1
        else:
            print(f"  Failed menu_id={mid}: {out[:80]}")
    print(f"Inserted: {success}/{len(missing)}")

# Verify
out = run_sql("SELECT COUNT(*) FROM sys_role_menu WHERE role_key = 'admin'")
print(f"\nTotal admin menus now: {out}")

# Show which menus admin has
out = run_sql("SELECT m.id, m.menu_name FROM sys_menu m INNER JOIN sys_role_menu rm ON m.id = rm.menu_id WHERE rm.role_key = 'admin' AND m.parent_id = 0 ORDER BY m.id")
print(f"\nAdmin top-level menus:\n{out}")

ssh.close()
