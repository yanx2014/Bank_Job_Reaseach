@echo off
setlocal EnableExtensions EnableDelayedExpansion

set "REPO=%USERPROFILE%\Projects\Bank_Job_Reaseach"
set "BRANCH=phase5-playwright-acceptance-gates"
set "PYTHON=%REPO%\.venv\Scripts\python.exe"

echo ============================================================
echo Phase 5 Gate - account creation transaction safety
echo Launcher version: 1
echo ============================================================
echo.
echo This Gate validates local code and a temporary test database only.
echo It does not access 1Password, Outlook, Workday, or the MCP tunnel.
echo It does not create an account or submit an application.
echo Keep the MCP tunnel stopped while this Gate is running.
echo.

echo [1/6] Verifying the repository...
if not exist "%REPO%\.git" goto :missing_repo
if not exist "%PYTHON%" goto :missing_python

set "DIRTY="
for /f "delims=" %%L in ('git -C "%REPO%" status --porcelain --untracked-files^=no 2^>nul') do set "DIRTY=1"
if defined DIRTY goto :dirty_repo

echo [2/6] Updating the dedicated Phase 5 branch...
git -C "%REPO%" fetch origin "%BRANCH%" || goto :git_failed
git -C "%REPO%" switch "%BRANCH%" || goto :git_failed
git -C "%REPO%" pull --ff-only origin "%BRANCH%" || goto :git_failed

echo [3/6] Installing the repository in the existing virtual environment...
"%PYTHON%" -m pip install -e "%REPO%" || goto :tests_failed

echo [4/6] Verifying the pending-creation guard is installed...
findstr /C:"AccountState.ACCOUNT_CREATION_PENDING" "%REPO%\src\ats_automation\auth\account_flow.py" >nul || goto :guard_missing

echo [5/6] Running focused account-lifecycle tests...
pushd "%REPO%"
"%PYTHON%" -m unittest tests.test_phase5_account_flow -v
if errorlevel 1 (
  popd
  goto :tests_failed
)

echo [6/6] Running the complete repository test suite...
"%PYTHON%" -m unittest discover -s tests -v
if errorlevel 1 (
  popd
  goto :tests_failed
)
popd

echo.
echo ============================================================
echo SUCCESS: Account-creation transaction Gate passed.
echo Pending state before credential provisioning: verified.
echo Successful transition to secure handoff: verified.
echo Ambiguous failure lockout and no automatic retry: verified.
echo External account created: no.
echo Application submitted: no.
echo Keep the MCP tunnel stopped until ChatGPT gives the next step.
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
echo No file was overwritten. Preserve or commit those changes before retrying.
goto :failed

:git_failed
echo FAILED: Git could not update the dedicated Phase 5 branch.
goto :failed

:guard_missing
echo FAILED: The pending account-creation guard is missing after the update.
goto :failed

:tests_failed
echo FAILED: The Phase 5 transaction tests did not pass.
goto :failed

:failed
echo.
echo ============================================================
echo The Gate did not complete successfully.
echo Copy the visible non-secret output into ChatGPT.
echo Never send a password, token, verification code, or reset link.
echo ============================================================
pause
exit /b 1
