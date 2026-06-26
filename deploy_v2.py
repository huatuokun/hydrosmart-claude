# -*- coding: utf-8 -*-
import paramiko, os, sys, time

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8')

HOST = '182.92.31.254'
USER = 'root'
PASS = 'YHkj1227'
LOCAL_DIST = r'C:\Users\Administrator\Documents\智能体\dadai-hydrosmart\admin-web\dist'
LOCAL_JAR = r'C:\Users\Administrator\Documents\智能体\dadai-hydrosmart\backend-java\target\sinodata-manage.jar'
LOCAL_SQL = r'C:\Users\Administrator\Documents\智能体\dadai-hydrosmart\backend-java\src\main\resources\db\migration_V3_menu_permission.sql'

def ssh_exec(ssh, cmd, timeout=60):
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

# 1. Backup
print("[1/6] Backup...")
ts = time.strftime('%Y%m%d-%H%M%S')
ssh_exec(ssh, 'cp -a /data/water_forest_admin /data/water_forest_admin.prev_%s 2>/dev/null' % ts)
ssh_exec(ssh, 'cp /data/sinodata-manage.jar /data/sinodata-manage.jar.prev_%s 2>/dev/null' % ts)
print("Backup: water_forest_admin.prev_%s, sinodata-manage.jar.prev_%s" % (ts, ts))

# 2. Run SQL migration
print("\n[2/6] SQL migration...")
sftp.put(LOCAL_SQL, '/tmp/migration_V3.sql')
out, err = ssh_exec(ssh, 'mysql -u he -phe2026 water < /tmp/migration_V3.sql 2>&1')
print(out[:200] if out else "SQL executed")

# 3. Upload frontend
print("\n[3/6] Upload frontend...")
count = upload_dir(sftp, LOCAL_DIST, '/data/water_forest_admin')
print("Uploaded %d files" % count)

# 4. Upload backend jar
print("\n[4/6] Upload backend jar...")
sftp.put(LOCAL_JAR, '/data/sinodata-manage.jar')
print("Uploaded sinodata-manage.jar")

# 5. Restart
print("\n[5/6] Restart services...")
out, _ = ssh_exec(ssh, 'nginx -t 2>&1 && nginx -s reload 2>&1')
print("Nginx: %s" % (out or "reloaded"))

out, _ = ssh_exec(ssh, 'pm2 restart java-backend --update-env 2>&1 || pm2 restart 6 --update-env 2>&1')
print("PM2: %s" % out[:200])

# 6. Verify
print("\n[6/6] Verify...")
time.sleep(5)

# Test login with DB user
out, _ = ssh_exec(ssh, 'curl -s http://127.0.0.1:8091/admin-api/auth/login -X POST -H "Content-Type: application/json" -d \'{"username":"admin","password":"hydrosmart2026"}\' 2>/dev/null | head -c 200')
print("Login(admin): %s" % out)

# Test login with new DB user
out, _ = ssh_exec(ssh, 'curl -s http://122.0.0.1:8091/admin-api/auth/login -X POST -H "Content-Type: application/json" -d \'{"username":"leader","password":"123456"}\' 2>/dev/null | head -c 100')
print("Login(leader): %s" % out[:100] if out else "leader login: connection issue")

# Test frontend
out, _ = ssh_exec(ssh, 'curl -s -o /dev/null -w "HTTP %{http_code}" http://127.0.0.1/admin/')
print("Frontend: %s" % out)

# Check PM2 status
out, _ = ssh_exec(ssh, 'pm2 ls java-backend 2>&1 | grep -E "status|online"')
print("PM2: %s" % out[:100])

sftp.close()
ssh.close()
print("\n=== Deploy Complete ===")
