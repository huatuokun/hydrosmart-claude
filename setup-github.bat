@echo off
chcp 65001 >nul
echo ============================================
echo   水电智能体 Claude 项目 - GitHub 初始化脚本
echo ============================================
echo.

REM 切换到脚本所在目录
cd /d "%~dp0"

REM 清除损坏的 .git
if exist ".git" (
    echo [1/6] 清除旧的 .git 目录...
    rmdir /s /q ".git"
    echo       完成。
) else (
    echo [1/6] 无需清除，直接初始化。
)

REM 初始化 git
echo [2/6] 初始化 Git 仓库...
git init -b main
git config user.name "huatuokun"
git config user.email "huatuokun@users.noreply.github.com"
echo       完成。

REM 添加文件并提交
echo [3/6] 添加文件并提交...
git add .
git commit -m "初始提交：水电智能体 Claude 项目文档与脚本"
echo       完成。

REM 提示输入 Token
echo.
echo [4/6] 创建 GitHub 仓库...
echo.
echo   请先确保你已生成 Personal Access Token (PAT):
echo   打开 https://github.com/settings/tokens?type=beta
echo   权限勾选: repo (全部)
echo.
set /p TOKEN="请粘贴你的 GitHub Token: "

if "%TOKEN%"=="" (
    echo Token 不能为空！请重新运行脚本。
    pause
    exit /b 1
)

REM 用 GitHub API 创建仓库
echo       正在创建仓库 hydrosmart-claude ...
curl -s -o nul -w "%%{http_code}" -X POST https://api.github.com/user/repos ^
  -H "Authorization: token %TOKEN%" ^
  -H "Accept: application/vnd.github+json" ^
  -d "{\"name\":\"hydrosmart-claude\",\"description\":\"水电智能体 HydroSmart - Claude 协作项目\",\"auto_init\":false}" > tmp_status.txt

set /p STATUS=<tmp_status.txt
del tmp_status.txt

if "%STATUS%"=="201" (
    echo       仓库创建成功！
) else if "%STATUS%"=="422" (
    echo       仓库已存在，跳过创建（直接推送）
) else (
    echo       创建失败，HTTP 状态码: %STATUS%
    echo       请检查 Token 是否正确，或手动去 https://github.com/new 创建仓库 hydrosmart-claude
    pause
    exit /b 1
)

REM 推送
echo [5/6] 推送到 GitHub...
git remote add origin https://huatuokun:%TOKEN%@github.com/huatuokun/hydrosmart-claude.git
git push -u origin main

echo.
echo [6/6] 清理 Token（从 git remote URL 中移除）...
git remote set-url origin https://github.com/huatuokun/hydrosmart-claude.git
echo       完成。

echo.
echo ============================================
echo   全部搞定！
echo   仓库地址: https://github.com/huatuokun/hydrosmart-claude
echo ============================================
echo.
pause
