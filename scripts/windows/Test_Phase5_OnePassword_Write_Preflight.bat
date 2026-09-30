@echo off
setlocal EnableExtensions EnableDelayedExpansion

set "REPO=%USERPROFILE%\Projects\Bank_Job_Reaseach"
set "BRANCH=phase5-playwright-acceptance-gates"
set "PYTHON=%REPO%\.venv\Scripts\python.exe"

echo ============================================================
echo Phase 5 Gate 9B - 1Password write-and-archive preflight
echo Launcher version: 1
echo ============================================================
echo.
echo This Gate creates one temporary Login in the dedicated vault
echo and immediately archives it. It never reads or prints its password.
echo It does not access Workday, Outlook, or the MCP tunnel.
echo Keep the MCP tunnel stopped.
echo.

echo [1/5] Verifying the repository...
if not exist "%REPO%\.git" goto :missing_repo
if not exist "%PYTHON%" goto :missing_python

set "DIRTY="
for /f "delims=" %%L in ('git -C "%REPO%" status --porcelain --untracked-files^=no 2^>nul') do set "DIRTY=1"
if defined DIRTY goto :dirty_repo

echo [2/5] Updating the dedicated Phase 5 branch...
git -C "%REPO%" fetch origin "%BRANCH%" || goto :git_failed
git -C "%REPO%" switch "%BRANCH%" || goto :git_failed
git -C "%REPO%" pull --ff-only origin "%BRANCH%" || goto :git_failed

echo [3/5] Installing the repository...
"%PYTHON%" -m pip install -e "%REPO%" || goto :tests_failed

echo [4/5] Running focused and complete tests...
pushd "%REPO%"
"%PYTHON%" -m unittest tests.test_auth -v
if errorlevel 1 (
  popd
  goto :tests_failed
)
"%PYTHON%" -m unittest discover -s tests -v
if errorlevel 1 (
  popd
  goto :tests_failed
)

echo [5/5] Running the isolated 1Password write preflight...
"%PYTHON%" scripts\phase5_onepassword_write_preflight.py
if errorlevel 1 (
  popd
  goto :preflight_failed
)
popd

echo.
echo ============================================================
echo SUCCESS: 1Password write-and-archive preflight passed.
echo Workday was not accessed.
echo No application was submitted.
echo Send the visible non-secret result to ChatGPT.
echo Keep the MCP tunnel stopped.
echo ============================================================
pause
exit /b 0

:missing_repo
echo FAILED: Repository not found at %REPO%.
goto :failed

:missing_python
echo FAILED: Virtual-environment Python not found at %PYTHON%.
goto :failed

:dirty_repo
echo FAILED: The repository contains modified tracked files.
goto :failed

:git_failed
echo FAILED: Git could not update the dedicated Phase 5 branch.
goto :failed

:tests_failed
echo FAILED: The 1Password preflight tests did not pass.
goto :failed

:preflight_failed
echo FAILED: The isolated 1Password write preflight did not pass.
echo Do not retry the Workday account-resolution Gate.
goto :failed

:failed
echo.
echo ============================================================
echo The Gate did not complete successfully.
echo Never send a password, token, verification code, or secret.
echo Keep the MCP tunnel stopped.
echo ============================================================
pause
exit /b 1
