@echo off
setlocal EnableExtensions EnableDelayedExpansion

set "REPO=%USERPROFILE%\Projects\Bank_Job_Reaseach"
set "BRANCH=phase5-playwright-acceptance-gates"
set "PYTHON=%REPO%\.venv\Scripts\python.exe"

echo ============================================================
echo Phase 5 Gate 12A - CDPQ authenticated application inventory
echo Launcher version: 1
echo ============================================================
echo.
echo This Gate signs in to the verified CDPQ Workday account and
echo inventories the visible My Information controls only.
echo It enters no personal data, uploads no CV, and never submits.
echo Keep the MCP tunnel stopped.
echo.

echo [1/7] Verifying the repository...
if not exist "%REPO%\.git" goto :missing_repo
if not exist "%PYTHON%" goto :missing_python

set "DIRTY="
for /f "delims=" %%L in ('git -C "%REPO%" status --porcelain --untracked-files^=no 2^>nul') do set "DIRTY=1"
if defined DIRTY goto :dirty_repo

echo [2/7] Updating the dedicated Phase 5 branch...
git -C "%REPO%" fetch origin "%BRANCH%" || goto :git_failed
git -C "%REPO%" switch "%BRANCH%" || goto :git_failed
git -C "%REPO%" pull --ff-only origin "%BRANCH%" || goto :git_failed

echo [3/7] Installing the repository in the existing virtual environment...
"%PYTHON%" -m pip install -e "%REPO%" || goto :tests_failed

echo [4/7] Verifying the authenticated-account precondition...
if not exist "%REPO%\runtime\phase5_workday_cdpq_verification_resend.json" goto :missing_reconciliation

echo [5/7] Running focused authenticated-inventory tests...
pushd "%REPO%"
"%PYTHON%" -m unittest tests.test_workday_cdpq_authenticated_inventory tests.test_workday_cdpq_verification_resend tests.test_adapters tests.test_auth -v
if errorlevel 1 (
  popd
  goto :tests_failed
)

echo [6/7] Running the complete repository test suite...
"%PYTHON%" -m unittest discover -s tests -v
if errorlevel 1 (
  popd
  goto :tests_failed
)

echo [7/7] Starting the controlled CDPQ authenticated inventory...
"%PYTHON%" scripts\phase5_workday_cdpq_authenticated_inventory.py
if errorlevel 1 (
  popd
  goto :live_failed
)
popd

echo.
echo ============================================================
echo SUCCESS: Phase 5 Gate 12A completed.
echo The verified account opened the My Information stage.
echo No personal data was entered and no application was submitted.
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

:missing_reconciliation
echo FAILED: The authenticated CDPQ reconciliation report is missing.
echo Run Gate 11A and reconcile the account as authenticated first.
goto :failed

:tests_failed
echo FAILED: The Phase 5 authenticated-inventory tests did not pass.
goto :failed

:live_failed
echo FAILED: Controlled authenticated inventory did not complete.
echo Do not retry automatically. Send only the visible non-secret output to ChatGPT.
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
