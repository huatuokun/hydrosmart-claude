# -*- coding: utf-8 -*-
import paramiko
import time
import sys
import os

os.environ['PYTHONIOENCODING'] = 'utf-8'

HOST = '182.92.31.254'
USER = 'root'
PASS = 'YHkj1227'

def ssh_exec(ssh, cmd, timeout=60):
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
    out = stdout.read().decode('utf-8', errors='replace')
    err = stderr.read().decode('utf-8', errors='replace')
    return out.strip(), err.strip()

def main():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    print("[1/7] Connecting to %s..." % HOST)
    ssh.connect(HOST, username=USER, password=PASS, timeout=10)
    print("Connected OK")

    # Step 1: Check current state
    print("\n[2/7] Checking server state...")
    out, _ = ssh_exec(ssh, 'cd /data/dadai-hydrosmart 2>/dev/null && git branch --show-current && git log --oneline -3')
    print(out if out else "Project not found at /data/dadai-hydrosmart")

    # Step 2: Pull latest code
    print("\n[3/7] Pulling latest code...")
    out, err = ssh_exec(ssh, 'cd /data/dadai-hydrosmart && git fetch origin 2>&1 && git checkout feature/ch15-admin-menu-huang 2>&1 && git pull origin feature/ch15-admin-menu-huang 2>&1', timeout=120)
    print(out[-500:] if out else "git pull done")

    # Step 3: Run SQL migration for menu tables
    print("\n[3.5/7] Running SQL migration for menu tables...")
    sql_path = '/data/dadai-hydrosmart/backend-java/src/main/resources/db/migration_V3_menu_permission.sql'
    out, err = ssh_exec(ssh, 'mysql -u he -phe2026 water < %s 2>&1 && echo "SQL migration done" || echo "SQL migration failed"' % sql_path, timeout=30)
    print(out if out else "SQL migration skipped (may already exist)")

    # Step 4: Build frontend
    print("\n[4/7] Building frontend...")
    out, err = ssh_exec(ssh, 'cd /data/dadai-hydrosmart/admin-web && npm run build 2>&1 | tail -5', timeout=120)
    print(out if out else "Frontend build done")

    # Step 5: Deploy frontend
    print("\n[5/7] Deploying frontend...")
    cmds = [
        'cp -a /data/water_forest_admin /data/water_forest_admin.prev 2>/dev/null; echo "backup done"',
        'rm -rf /data/water_forest_admin.new',
        'cp -r /data/dadai-hydrosmart/admin-web/dist /data/water_forest_admin.new',
        'rm -rf /data/water_forest_admin',
        'mv /data/water_forest_admin.new /data/water_forest_admin',
        'test -f /data/water_forest_admin/index.html && echo "Frontend deployed OK" || echo "Frontend deploy FAILED"'
    ]
    for cmd in cmds:
        out, _ = ssh_exec(ssh, cmd)
        if out: print(out)

    # Step 6: Build backend
    print("\n[6/7] Building backend...")
    out, err = ssh_exec(ssh, 'cd /data/dadai-hydrosmart/backend-java && mvn clean package -DskipTests -q 2>&1 | tail -3', timeout=180)
    print(out if out else "Backend build done")

    out, err = ssh_exec(ssh, 'cp -a /data/sinodata-manage.jar /data/sinodata-manage.jar.prev 2>/dev/null && cp /data/dadai-hydrosmart/backend-java/target/sinodata-manage.jar /data/sinodata-manage.jar && echo "Backend jar deployed OK"')
    print(out)

    # Step 7: Restart services
    print("\n[7/7] Restarting services...")
    out, err = ssh_exec(ssh, 'nginx -t 2>&1 && nginx -s reload 2>&1 && echo "Nginx reloaded OK"')
    print(out if out else err)

    out, err = ssh_exec(ssh, 'pm2 restart java-backend --update-env 2>&1 || pm2 restart 6 --update-env 2>&1')
    print(out[:300] if out else err[:300])

    # Verify
    print("\n=== Verification ===")
    time.sleep(5)
    out, _ = ssh_exec(ssh, 'pm2 ls 2>&1 | head -15')
    print(out)

    out, _ = ssh_exec(ssh, 'curl -s -o /dev/null -w "HTTP %{http_code}" http://127.0.0.1/admin/ 2>/dev/null')
    print("Frontend: %s" % out)

    out, _ = ssh_exec(ssh, 'curl -s http://127.0.0.1:8091/admin-api/auth/profile 2>/dev/null | head -c 200')
    print("Auth API: %s" % out)

    out, _ = ssh_exec(ssh, 'pm2 logs java-backend --lines 5 --nostream 2>&1 | tail -5')
    print("Backend logs:\n%s" % out)

    ssh.close()
    print("\n=== Deployment Complete ===")

if __name__ == '__main__':
    main()
