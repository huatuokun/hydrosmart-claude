# -*- coding: utf-8 -*-
import paramiko
import os, sys, time

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8')

HOST = '182.92.31.254'
USER = 'root'
PASS = 'YHkj1227'
LOCAL_DIST = r'C:\Users\Administrator\Documents\智能体\dadai-hydrosmart\admin-web\dist'

def ssh_exec(ssh, cmd, timeout=30):
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
    return stdout.read().decode('utf-8', errors='replace').strip(), stderr.read().decode('utf-8', errors='replace').strip()

def upload_dir(sftp, local_dir, remote_dir):
    count = 0
    for root, dirs, files in os.walk(local_dir):
        rel = os.path.relpath(root, local_dir)
        remote_path = os.path.join(remote_dir, rel).replace('\\', '/') if rel != '.' else remote_dir
        try:
            sftp.stat(remote_path)
        except:
            try:
                sftp.mkdir(remote_path)
            except:
                pass
        for f in files:
            local_file = os.path.join(root, f)
            remote_file = os.path.join(remote_path, f).replace('\\', '/')
            sftp.put(local_file, remote_file)
            count += 1
    return count

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, username=USER, password=PASS, timeout=10)
sftp = ssh.open_sftp()

# 1. Upload frontend to CORRECT path
print("[1/3] Upload frontend to /data/water_forest_admin/...")
count = upload_dir(sftp, LOCAL_DIST, '/data/water_forest_admin')
print("Uploaded %d files" % count)

# 2. Check database users
print("\n[2/3] Check database users...")
out, _ = ssh_exec(ssh, 'mysql -u he -phe2026 water -e "SELECT id, username, real_name, role FROM sys_user LIMIT 10;" 2>/dev/null')
print(out if out else "sys_user table not found or empty")

# Check sys_role
out, _ = ssh_exec(ssh, 'mysql -u he -phe2026 water -e "SELECT role_key, role_name FROM sys_role;" 2>/dev/null')
print("\nRoles: %s" % (out if out else "sys_role not found"))

# Check sys_menu count
out, _ = ssh_exec(ssh, 'mysql -u he -phe2026 water -e "SELECT COUNT(*) as cnt FROM sys_menu;" 2>/dev/null')
print("Menus: %s" % (out if out else "sys_menu not found"))

# 3. Reload nginx
print("\n[3/3] Reload nginx...")
out, _ = ssh_exec(ssh, 'nginx -s reload 2>&1')
print(out if out else "Nginx reloaded")

# Test
time.sleep(2)
out, _ = ssh_exec(ssh, 'curl -s -o /dev/null -w "HTTP %{http_code}" http://127.0.0.1/admin/')
print("Frontend: %s" % out)

sftp.close()
ssh.close()
