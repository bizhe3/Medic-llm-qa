@echo off
setlocal enabledelayedexpansion

:: ======= 获取 commit message =======
if "%~1"=="" (
    :: 默认 commit message（包含日期时间）
    for /f "tokens=1-5 delims=/.: " %%d in ("%date% %time%") do (
        set MSG=auto: update %%d-%%e-%%f %%g:%%h
    )
) else (
    set MSG=%*
)

:: ======= 检查是否有变更 =======
for /f %%i in ('git status --porcelain ^| findstr /r /v "^$"') do (
    set CHANGES=1
)

if not defined CHANGES (
    echo.
    echo ⚠ 没有检测到文件变更，不执行 commit/push。
    echo.
    exit /b 0
)

echo.
echo 📂 检测到如下变更:
git status
echo.

:: ======= 执行 git add =======
echo ➕ git add .
git add .

:: ======= 执行 git commit =======
echo 📝 git commit -m "%MSG%"
git commit -m "%MSG%"
echo.

:: ======= 执行 git push =======
echo 🚀 git push
git push
echo.

echo ====================================================
echo  ✅ GitHub Push 完成！
echo  ✨ Commit Message: %MSG%
echo ====================================================
echo.

endlocal
