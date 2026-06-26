@echo off
chcp 65001 >nul 2>&1
echo ========================================
echo   HydroSmart 部署脚本 - ch15/ch17
echo ========================================
echo.

set SERVER=182.92.31.254
set PASS=YHkj1227
set PROJECT=C:\Users\Administrator\Documents\智能体\dadai-hydrosmart

echo [1/6] 构建前端...
cd /d "%PROJECT%\admin-web"
call npm run build
if errorlevel 1 (echo 前端构建失败! & exit /b 1)
echo 前端构建完成 ✓
echo.

echo [2/6] 构建后端...
cd /d "%PROJECT%\backend-java"
call mvn clean package -DskipTests -q
if errorlevel 1 (echo 后端构建失败! & exit /b 1)
echo 后端构建完成 ✓
echo.

echo [3/6] 上传前端dist到服务器...
cd /d "%PROJECT%"
echo y | plink -batch -pw %PASS% root@%SERVER% "mkdir -p /data/release_upload/admin-web-dist" 2>nul
pscp -batch -pw %PASS% -r admin-web\dist\* root@%SERVER%:/data/release_upload/admin-web-dist/
if errorlevel 1 (echo 使用scp替代...)
scp -o StrictHostKeyChecking=no -r admin-web\dist\* root@%SERVER%:/data/release_upload/admin-web-dist/ 2>nul
echo 前端上传完成 ✓
echo.

echo [4/6] 上传后端jar到服务器...
scp -o StrictHostKeyChecking=no backend-java\target\sinodata-manage.jar root@%SERVER%:/data/release_upload/sinodata-manage.jar 2>nul
echo 后端上传完成 ✓
echo.

echo [5/6] 服务器部署...
ssh -o StrictHostKeyChecking=no root@%SERVER% "cd /data && echo '---备份---' && cp -a /data/water_forest_admin /data/water_forest_admin.prev && cp -a /data/sinodata-manage.jar /data/sinodata-manage.jar.prev && echo '---切换---' && rm -rf /data/water_forest_admin.new && cp -a /data/release_upload/admin-web-dist /data/water_forest_admin.new && rm -rf /data/dist.prev && mv /data/water_forest_admin /data/dist.prev && mv /data/water_forest_admin.new /data/water_forest_admin && cp /data/release_upload/sinodata-manage.jar /data/sinodata-manage.jar && echo '---Nginx---' && nginx -t && nginx -s reload && echo '---PM2---' && pm2 restart java-backend --update-env && echo '---验证---' && pm2 ls && curl -I http://127.0.0.1/admin/"
if errorlevel 1 (echo 服务器部署可能需要手动操作 & echo 请手动SSH到服务器执行 & goto :manual)
echo 服务器部署完成 ✓
echo.

echo [6/6] 部署完成！
echo.
echo 验证步骤：
echo   1. 浏览器打开 http://182.92.31.254/admin/
echo   2. 应该跳转到登录页
echo   3. 输入 wangzy / 123456 登录
echo   4. 检查菜单是否正确显示
echo.
echo 回滚命令（如需）：
echo   ssh root@%SERVER% "cd /data && rm -rf /data/water_forest_admin && mv /data/dist.prev /data/water_forest_admin && cp /data/sinodata-manage.jar.prev /data/sinodata-manage.jar && nginx -s reload && pm2 restart java-backend"
echo.
pause
exit /b 0

:manual
echo.
echo === 手动部署命令 ===
echo.
echo 1. SSH到服务器:
echo    ssh root@182.92.31.254
echo.
echo 2. 备份:
echo    cp -a /data/water_forest_admin /data/water_forest_admin.prev
echo    cp -a /data/sinodata-manage.jar /data/sinodata-manage.jar.prev
echo.
echo 3. 拉取代码（服务器上执行）:
echo    cd /data/dadai-hydrosmart
echo    git fetch origin
echo    git checkout feature/ch15-admin-menu-huang
echo    git pull origin feature/ch15-admin-menu-huang
echo.
echo 4. 构建前端:
echo    cd admin-web ^&^& npm run build
echo    rm -rf /data/water_forest_admin
echo    cp -r dist /data/water_forest_admin
echo.
echo 5. 构建后端:
echo    cd ../backend-java ^&^& mvn clean package -DskipTests -q
echo    cp target/sinodata-manage.jar /data/sinodata-manage.jar
echo.
echo 6. 重启:
echo    nginx -t ^&^& nginx -s reload
echo    pm2 restart java-backend --update-env
echo    pm2 logs java-backend --lines 50
echo.
pause
