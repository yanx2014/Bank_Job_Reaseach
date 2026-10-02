@echo off
setlocal EnableExtensions EnableDelayedExpansion

set "REPO=%USERPROFILE%\Projects\Bank_Job_Reaseach"
set "BRANCH=phase5-playwright-acceptance-gates"
set "PYTHON=%REPO%\.venv\Scripts\python.exe"

echo ============================================================
echo Phase 5 Gate - CDPQ provisional credential cleanup
echo Launcher version: 1
echo ============================================================
echo.
echo This Gate archives exactly one reconciled provisional CDPQ Login
echo and reopens only its locked local account state.
echo It does not read the password, access Workday, or submit.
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

echo [3/6] Installing the repository...
"%PYTHON%" -m pip install -e "%REPO%" || goto :tests_failed

echo [4/6] Verifying the required safe reports...
if not exist "%REPO%\runtime\phase5_workday_cdpq_account_resolution.json" goto :missing_reports
if not exist "%REPO%\runtime\phase5_workday_cdpq_account_reconciliation.json" goto :missing_reports

echo [5/6] Running focused and complete tests...
pushd "%REPO%"
"%PYTHON%" -m unittest tests.test_workday_cdpq_provisional_cleanup tests.test_workday_cdpq_account_resolution -v
if errorlevel 1 (
  popd
  goto :tests_failed
)
"%PYTHON%" -m unittest discover -s tests -v
if errorlevel 1 (
  popd
  goto :tests_failed
)

echo [6/6] Archiving the reconciled provisional Login...
"%PYTHON%" scripts\phase5_workday_cdpq_provisional_cleanup.py
if errorlevel 1 (
  popd
  goto :gate_failed
)
popd

echo.
echo ============================================================
echo SUCCESS: CDPQ provisional credential cleanup passed.
echo Workday was not accessed and no application was submitted.
echo Send the visible non-secret output to ChatGPT.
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

:missing_reports
echo FAILED: A required safe report is missing.
goto :failed

:tests_failed
echo FAILED: The provisional-cleanup tests did not pass.
goto :failed

:gate_failed
echo FAILED: The cleanup did not complete safely. Do not retry Workday.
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
