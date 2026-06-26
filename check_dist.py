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

# Check if server dist has the new API functions
print("=== Check server frontend JS for API functions ===")
out, _ = ssh_exec(ssh, 'grep -l "daily-reports\\|data/water\\|device/rain-points" /data/water_forest_admin/js/*.js 2>/dev/null || echo "NOT FOUND"')
print("Files with new API calls: %s" % out)

# Check if the frontend JS has the new controller endpoints
out, _ = ssh_exec(ssh, 'grep -c "dispatch/daily-reports" /data/water_forest_admin/js/app.*.js 2>/dev/null || echo "0"')
print("daily-reports in app.js: %s" % out)

out, _ = ssh_exec(ssh, 'grep -c "data/water" /data/water_forest_admin/js/app.*.js 2>/dev/null || echo "0"')
print("data/water in app.js: %s" % out)

# Check the adminRuntime functions in the built JS
out, _ = ssh_exec(ssh, 'grep -o "getDailyReports\\|getWaterData\\|getRainfallData" /data/water_forest_admin/js/app.*.js 2>/dev/null | sort | uniq -c || echo "NONE"')
print("API functions in built JS: %s" % out)

# Compare local dist hash vs server dist hash
print("\n=== Compare dist ===")
out, _ = ssh_exec(ssh, 'md5sum /data/water_forest_admin/js/app.*.js 2>/dev/null')
print("Server: %s" % out)

ssh.close()
