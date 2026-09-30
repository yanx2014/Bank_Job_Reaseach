@echo off
setlocal EnableExtensions EnableDelayedExpansion

set "REPO=%USERPROFILE%\Projects\Bank_Job_Reaseach"
set "BRANCH=phase5-playwright-acceptance-gates"
set "PYTHON=%REPO%\.venv\Scripts\python.exe"

echo ============================================================
echo Phase 5 Gate 9A - CDPQ Workday read-only reconciliation
echo Launcher version: 1
echo ============================================================
echo.
echo This Gate does not retry account creation.
echo It reads safe local state, 1Password item-list metadata, and
echo authenticated Outlook message metadata only.
echo It never reads passwords or email bodies and never submits an application.
echo Keep the MCP tunnel stopped.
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

echo [4/6] Verifying the ambiguous account-resolution report...
if not exist "%REPO%\runtime\phase5_workday_cdpq_account_resolution.json" goto :missing_report

echo [5/6] Running focused and complete tests...
pushd "%REPO%"
"%PYTHON%" -m unittest tests.test_auth tests.test_workday_cdpq_account_reconciliation -v
if errorlevel 1 (
  popd
  goto :tests_failed
)
"%PYTHON%" -m unittest discover -s tests -v
if errorlevel 1 (
  popd
  goto :tests_failed
)

echo [6/6] Running read-only reconciliation...
"%PYTHON%" scripts\phase5_workday_cdpq_account_reconciliation.py
if errorlevel 1 (
  popd
  goto :reconciliation_failed
)
popd

echo.
echo ============================================================
echo SUCCESS: Read-only CDPQ reconciliation completed.
echo No account-creation retry occurred.
echo No 1Password item was changed.
echo No application was submitted.
echo Send the visible non-secret outcome to ChatGPT.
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
echo No file was overwritten. Preserve or commit those changes before retrying.
goto :failed

:git_failed
echo FAILED: Git could not update the dedicated Phase 5 branch.
goto :failed

:missing_report
echo FAILED: The ambiguous account-resolution safe report is missing.
goto :failed

:tests_failed
echo FAILED: The reconciliation tests did not pass.
goto :failed

:reconciliation_failed
echo FAILED: Read-only reconciliation did not complete.
echo The account remains locked. Do not retry account creation.
goto :failed

:failed
echo.
echo ============================================================
echo The Gate did not complete successfully.
echo Never send a password, token, verification code, reset link, or device code.
echo Keep the MCP tunnel stopped.
echo ============================================================
pause
exit /b 1
