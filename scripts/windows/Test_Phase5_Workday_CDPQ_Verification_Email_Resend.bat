@echo off
setlocal EnableExtensions EnableDelayedExpansion

set "REPO=%USERPROFILE%\Projects\Bank_Job_Reaseach"
set "BRANCH=phase5-playwright-acceptance-gates"
set "PYTHON=%REPO%\.venv\Scripts\python.exe"

echo ============================================================
echo Phase 5 Gate 11A - CDPQ Workday verification-email resend
echo Launcher version: 1
echo ============================================================
echo.
echo This Gate signs in with the exact-origin 1Password Login and
echo requests at most one verification-email resend from Workday.
echo It never prints credentials or verification material.
echo It never submits a job application.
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

echo [4/7] Verifying the successful account-resolution precondition...
if not exist "%REPO%\runtime\phase5_workday_cdpq_account_resolution.json" goto :missing_resolution

echo [5/7] Running focused verification-resend tests...
pushd "%REPO%"
"%PYTHON%" -m unittest tests.test_workday_cdpq_verification_resend tests.test_workday_cdpq_email_verification tests.test_auth -v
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

echo [7/7] Starting the one-shot CDPQ verification-email resend...
"%PYTHON%" scripts\phase5_workday_cdpq_verification_resend.py
if errorlevel 1 (
  popd
  goto :live_failed
)
popd

echo.
echo ============================================================
echo SUCCESS: Phase 5 Gate 11A completed.
echo If the resolution is already_verified, do not run Gate 11.
echo The local account state is reconciled as authenticated.
echo No application was submitted.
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

:missing_resolution
echo FAILED: The successful CDPQ account-resolution report is missing.
goto :failed

:tests_failed
echo FAILED: The Phase 5 verification-resend tests did not pass.
goto :failed

:live_failed
echo FAILED: Controlled verification-email resend did not complete.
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
