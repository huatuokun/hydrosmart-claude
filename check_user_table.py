# -*- coding: utf-8 -*-
import paramiko
import os, sys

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

# Check what user table exists
print("=== Check user tables ===")
out, _ = ssh_exec(ssh, 'mysql -u he -phe2026 water -e "SHOW TABLES LIKE \'%user%\';" 2>/dev/null')
print(out)

# Check if admin_user or sys_user exists
out, _ = ssh_exec(ssh, 'mysql -u he -phe2026 water -e "SHOW TABLES;" 2>/dev/null | grep -i "user\\|admin"')
print("User tables: %s" % out)

# Try to find the user table used by the backend
out, _ = ssh_exec(ssh, 'mysql -u he -phe2026 water -e "DESCRIBE sys_user;" 2>/dev/null')
if out and 'username' in out.lower():
    print("\nsys_user columns:\n%s" % out)
    out, _ = ssh_exec(ssh, 'mysql -u he -phe2026 water -e "SELECT id, username, role FROM sys_user LIMIT 5;" 2>/dev/null')
    print("Users: %s" % out)
else:
    print("\nsys_user not found, checking admin_user...")
    out, _ = ssh_exec(ssh, 'mysql -u he -phe2026 water -e "DESCRIBE admin_user;" 2>/dev/null')
    if out:
        print("admin_user columns:\n%s" % out)
    else:
        # List ALL tables
        out, _ = ssh_exec(ssh, 'mysql -u he -phe2026 water -e "SHOW TABLES;" 2>/dev/null')
        print("All tables:\n%s" % out)

# Check backend code for user entity
print("\n=== Check AuthController for user table ===")
out, _ = ssh_exec(ssh, 'grep -r "sys_user\\|admin_user\\|SELECT.*FROM.*user" /data/sinodata-manage.jar 2>/dev/null | head -5')
print(out if out else "Cannot grep jar")

ssh.close()
