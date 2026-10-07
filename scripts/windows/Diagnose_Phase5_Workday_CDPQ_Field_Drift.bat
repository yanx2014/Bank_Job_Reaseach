@echo off
setlocal EnableExtensions EnableDelayedExpansion

set "REPO=%USERPROFILE%\Projects\Bank_Job_Reaseach"
set "BRANCH=phase5-playwright-acceptance-gates"
set "PYTHON=%REPO%\.venv\Scripts\python.exe"

echo ============================================================
echo Phase 5 CDPQ read-only field drift diagnostic
echo Launcher version: 1
echo ============================================================
echo.
echo This diagnostic signs in to the exact CDPQ Workday origin and
echo compares safe form labels, types and required flags only.
echo It reads no form values and fills nothing. Keep the MCP tunnel stopped.
echo.

echo [1/6] Verifying the repository and prior failed report...
if not exist "%REPO%\.git" goto :missing_repo
if not exist "%PYTHON%" goto :missing_python
if not exist "%REPO%\runtime\phase5_workday_cdpq_controlled_fill.json" goto :missing_report
set "DIRTY="
for /f "delims=" %%L in ('git -C "%REPO%" status --porcelain --untracked-files^=no 2^>nul') do set "DIRTY=1"
if defined DIRTY goto :dirty_repo

echo [2/6] Updating the dedicated Phase 5 branch...
git -C "%REPO%" fetch origin "%BRANCH%" || goto :git_failed
git -C "%REPO%" switch "%BRANCH%" || goto :git_failed
git -C "%REPO%" pull --ff-only origin "%BRANCH%" || goto :git_failed

echo [3/6] Installing the repository in the existing virtual environment...
"%PYTHON%" -m pip install -e "%REPO%" || goto :tests_failed

echo [4/6] Running focused regression tests...
pushd "%REPO%"
"%PYTHON%" -m unittest tests.test_phase5_cdpq_controlled_fill tests.test_phase5_cdpq_pilot_orchestrator -v
if errorlevel 1 (
  popd
  goto :tests_failed
)

echo [5/6] Running the complete repository test suite...
"%PYTHON%" -m unittest discover -s tests -v
if errorlevel 1 (
  popd
  goto :tests_failed
)

echo [6/6] Reading the current Workday field definitions...
"%PYTHON%" scripts\phase5_workday_cdpq_controlled_fill.py --inspect-fields
if errorlevel 1 (
  popd
  goto :diagnostic_failed
)
popd

echo.
echo ============================================================
echo SUCCESS: Read-only field drift diagnostic completed.
echo Send the safe field comparison shown above to ChatGPT.
echo No form value was read or entered; no application was submitted.
echo Do not rerun the controlled fill until its field mapping is reviewed.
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
:missing_report
echo FAILED: The prior controlled-fill report is missing.
goto :failed
:dirty_repo
echo FAILED: The repository contains modified tracked files.
echo No file was overwritten. Preserve or commit those changes before retrying.
goto :failed
:git_failed
echo FAILED: Git could not update the dedicated Phase 5 branch.
goto :failed
:tests_failed
echo FAILED: The test suite did not pass. No Workday form was read.
goto :failed
:diagnostic_failed
echo FAILED: Read-only field diagnostic stopped safely.
echo Send only the visible non-secret category to ChatGPT.
goto :failed
:failed
echo.
echo ============================================================
echo The diagnostic did not complete. Never send a password,
echo token, verification code, reset link, or form value.
echo Keep the MCP tunnel stopped.
echo ============================================================
pause
exit /b 1
