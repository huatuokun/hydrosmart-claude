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
    out = stdout.read().decode('utf-8', errors='replace').strip()
    err = stderr.read().decode('utf-8', errors='replace').strip()
    return out, err

# Step 1: Check what's in sys_role_menu
print("=== Current sys_role_menu ===")
out, _ = run_sql("SELECT COUNT(*) FROM sys_role_menu")
print(f"Total rows: {out}")

out, _ = run_sql("SELECT role_id, COUNT(*) as cnt FROM sys_role_menu GROUP BY role_id")
print(f"By role: {out}")

# Step 2: Get all menu IDs
print("\n=== All menu IDs ===")
out, _ = run_sql("SELECT id FROM sys_menu ORDER BY id")
menu_ids = [x.strip() for x in out.split('\n') if x.strip() and x.strip() != 'id']
print(f"Menu IDs count: {len(menu_ids)}")

# Step 3: Get existing role_id=1 mappings
out, _ = run_sql("SELECT menu_id FROM sys_role_menu WHERE role_id = 1")
existing = set(x.strip() for x in out.split('\n') if x.strip() and x.strip() != 'menu_id')
print(f"Existing role_id=1 mappings: {len(existing)}")

# Step 4: Insert missing mappings for role_id=1
missing = [mid for mid in menu_ids if mid not in existing]
print(f"Missing mappings to insert: {len(missing)}")

if missing:
    # Insert in batches of 10
    for i in range(0, len(missing), 10):
        batch = missing[i:i+10]
        values = ', '.join([f'(1, {mid})' for mid in batch])
        sql = f"INSERT INTO sys_role_menu (role_id, menu_id) VALUES {values}"
        out, err = run_sql(sql)
        if err:
            print(f"Batch {i//10 + 1} error: {err[:100]}")
        else:
            print(f"Batch {i//10 + 1}: inserted {len(batch)} rows")

# Step 5: Verify
print("\n=== Verification ===")
out, _ = run_sql("SELECT COUNT(*) FROM sys_role_menu WHERE role_id = 1")
print(f"Admin menu count: {out}")

# Step 6: Restart backend
print("\n=== Restarting backend ===")
stdin, stdout, stderr = ssh.exec_command("pm2 restart java-backend 2>&1 || pm2 restart 6 2>&1", timeout=10)
print(stdout.read().decode('utf-8', errors='replace').strip()[:200])

ssh.close()
