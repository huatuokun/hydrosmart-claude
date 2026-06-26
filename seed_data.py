# -*- coding: utf-8 -*-
import paramiko, os, sys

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

# Check current data
print("=== Current Data ===")
for tbl in ['sys_user', 'sys_role', 'sys_menu', 'sys_user_role', 'sys_role_menu']:
    out, _ = ssh_exec(ssh, f'mysql -u he -phe2026 water -e "SELECT COUNT(*) as cnt FROM {tbl};" 2>/dev/null')
    print(f"{tbl}: {out}")

# Insert sys_user_role mapping for admin user
print("\n=== Inserting sys_user_role ===")
sql1 = """
INSERT INTO sys_user_role (user_id, role_id)
SELECT u.id, r.id FROM sys_user u, sys_role r
WHERE u.username = 'admin' AND r.role_key = 'admin'
AND NOT EXISTS (SELECT 1 FROM sys_user_role WHERE user_id = u.id AND role_id = r.id);
"""
out, err = ssh_exec(ssh, f'mysql -u he -phe2026 water -e "{sql1}" 2>&1')
print(f"Result: {out or 'OK'}")

# Verify
out, _ = ssh_exec(ssh, 'mysql -u he -phe2026 water -e "SELECT * FROM sys_user_role;" 2>/dev/null')
print(f"sys_user_role: {out}")

ssh.close()
