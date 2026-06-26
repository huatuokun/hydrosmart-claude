# -*- coding: utf-8 -*-
import paramiko, os, sys
os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8')

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect('182.92.31.254', username='root', password='YHkj1227', timeout=10)

def run_sql(sql):
    stdin, stdout, stderr = ssh.exec_command(f'mysql -u he -phe2026 water -e "{sql}" 2>/dev/null', timeout=10)
    return stdout.read().decode('utf-8', errors='replace').strip()

print("=== sys_user ===")
print(run_sql("SELECT id, username, role FROM sys_user"))

print("\n=== sys_role ===")
print(run_sql("SELECT id, role_key, role_name FROM sys_role"))

print("\n=== sys_user_role ===")
print(run_sql("SELECT * FROM sys_user_role"))

print("\n=== sys_role_menu (first 10) ===")
print(run_sql("SELECT role_id, menu_id FROM sys_role_menu LIMIT 10"))

print("\n=== sys_menu (first 10) ===")
print(run_sql("SELECT id, parent_id, menu_name, permission_code FROM sys_menu LIMIT 10"))

ssh.close()
