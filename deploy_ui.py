# -*- coding: utf-8 -*-
import paramiko, os, sys, time

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8')

HOST = '182.92.31.254'
USER = 'root'
PASS = 'YHkj1227'
LOCAL_DIST = r'C:\Users\Administrator\Documents\智能体\dadai-hydrosmart\admin-web\dist'

def ssh_exec(ssh, cmd, timeout=60):
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
    return stdout.read().decode('utf-8', errors='replace').strip(), stderr.read().decode('utf-8', errors='replace').strip()

def upload_dir(sftp, local_dir, remote_dir):
    count = 0
    for root, dirs, files in os.walk(local_dir):
        rel = os.path.relpath(root, local_dir)
        remote_path = os.path.join(remote_dir, rel).replace('\\', '/') if rel != '.' else remote_dir
        try: sftp.stat(remote_path)
        except:
            try: sftp.mkdir(remote_path)
            except: pass
        for f in files:
            sftp.put(os.path.join(root, f), os.path.join(remote_path, f).replace('\\', '/'))
            count += 1
    return count

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, username=USER, password=PASS, timeout=10)
sftp = ssh.open_sftp()

ts = time.strftime('%Y%m%d-%H%M%S')

# Backup
print("[1/4] Backup...")
ssh_exec(ssh, 'cp -a /data/water_forest_admin /data/water_forest_admin.prev_%s 2>/dev/null' % ts)

# Upload frontend
print("[2/4] Upload frontend dist...")
count = upload_dir(sftp, LOCAL_DIST, '/data/water_forest_admin')
print("Uploaded %d files" % count)

# Reload nginx
print("[3/4] Reload nginx...")
out, _ = ssh_exec(ssh, 'nginx -t 2>&1 && nginx -s reload 2>&1')
print("Nginx: %s" % (out or "reloaded"))

# Verify
print("[4/4] Verify...")
time.sleep(2)
out, _ = ssh_exec(ssh, 'curl -s -o /dev/null -w "HTTP %{http_code}" http://127.0.0.1/admin/')
print("Frontend: %s" % out)

out, _ = ssh_exec(ssh, 'ls -la /data/water_forest_admin/js/app.*.js 2>/dev/null | wc -l')
print("JS files: %s" % out)

sftp.close()
ssh.close()
print("\n=== UI Deploy Complete ===")
