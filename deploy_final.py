# -*- coding: utf-8 -*-
import paramiko
import os
import sys
import time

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
    out = stdout.read().decode('utf-8', errors='replace')
    err = stderr.read().decode('utf-8', errors='replace')
    return out.strip(), err.strip()

def upload_dir(sftp, local_dir, remote_dir):
    """Recursively upload directory"""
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

def main():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(HOST, username=USER, password=PASS, timeout=10)
    sftp = ssh.open_sftp()

    # Step 1: Backup
    print("[1/6] Backup...")
    ts = time.strftime('%Y%m%d-%H%M%S')
    ssh_exec(ssh, 'cp -a /data/dist /data/dist_backup_%s 2>/dev/null' % ts)
    ssh_exec(ssh, 'cp /data/sinodata-manage.jar /data/sinodata-manage.jar.bak_%s 2>/dev/null' % ts)
    print("Backup done: dist_backup_%s, sinodata-manage.jar.bak_%s" % (ts, ts))

    # Step 2: Run SQL migration
    print("\n[2/6] Run SQL migration...")
    sftp.put(LOCAL_SQL, '/tmp/migration_V3.sql')
    out, err = ssh_exec(ssh, 'mysql -u he -phe2026 water < /tmp/migration_V3.sql 2>&1')
    print(out if out else "SQL executed (may show duplicate errors if tables exist)")

    # Step 3: Upload frontend
    print("\n[3/6] Upload frontend dist...")
    count = upload_dir(sftp, LOCAL_DIST, '/data/dist')
    print("Uploaded %d files to /data/dist" % count)

    # Step 4: Upload backend jar
    print("\n[4/6] Upload backend jar...")
    sftp.put(LOCAL_JAR, '/data/sinodata-manage.jar')
    print("Uploaded sinodata-manage.jar")

    # Step 5: Restart services
    print("\n[5/6] Restart services...")
    out, err = ssh_exec(ssh, 'nginx -t 2>&1 && nginx -s reload 2>&1')
    print("Nginx: %s" % (out or err))

    out, err = ssh_exec(ssh, 'pm2 restart java-backend --update-env 2>&1 || pm2 restart 6 --update-env 2>&1')
    print("PM2: %s" % out[:200])

    # Step 6: Verify
    print("\n[6/6] Verify...")
    time.sleep(5)
    out, _ = ssh_exec(ssh, 'pm2 ls 2>&1')
    print(out[:400])

    out, _ = ssh_exec(ssh, 'curl -s -o /dev/null -w "HTTP %{http_code}" http://127.0.0.1/admin/')
    print("Frontend: %s" % out)

    out, _ = ssh_exec(ssh, 'curl -s http://127.0.0.1:8091/admin-api/auth/login -X POST -H "Content-Type: application/json" -d \'{"username":"wangzy","password":"123456"}\' 2>/dev/null | head -c 300')
    print("Login API: %s" % out)

    sftp.close()
    ssh.close()
    print("\n=== Deployment Complete ===")

if __name__ == '__main__':
    main()
