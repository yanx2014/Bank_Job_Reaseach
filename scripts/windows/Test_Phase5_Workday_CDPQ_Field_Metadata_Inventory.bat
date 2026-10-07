@echo off
setlocal EnableExtensions EnableDelayedExpansion

set "REPO=%USERPROFILE%\Projects\Bank_Job_Reaseach"
set "BRANCH=phase5-playwright-acceptance-gates"
set "PYTHON=%REPO%\.venv\Scripts\python.exe"

echo ============================================================
echo Phase 5 Gate 12B - CDPQ safe field metadata inventory
echo Launcher version: 1
echo ============================================================
echo.
echo This Gate reads field labels, input types and required flags only.
echo It reads no field values, enters no personal data, uploads no resume,
echo and never submits an application. Keep the MCP tunnel stopped.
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

echo [4/7] Verifying the Gate 12A precondition...
if not exist "%REPO%\runtime\phase5_workday_cdpq_authenticated_inventory.json" goto :missing_inventory

echo [5/7] Running focused field-metadata tests...
pushd "%REPO%"
"%PYTHON%" -m unittest tests.test_workday_cdpq_field_metadata_inventory tests.test_workday_cdpq_authenticated_inventory tests.test_adapters tests.test_auth -v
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

echo [7/7] Starting the controlled CDPQ field metadata inventory...
"%PYTHON%" scripts\phase5_workday_cdpq_field_metadata_inventory.py
if errorlevel 1 (
  popd
  goto :live_failed
)
popd

echo.
echo ============================================================
echo SUCCESS: Phase 5 Gate 12B completed.
echo Safe field metadata was inventoried without reading values.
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

:missing_inventory
echo FAILED: The successful Gate 12A report is missing.
echo Run Gate 12A successfully before Gate 12B.
goto :failed

:tests_failed
echo FAILED: The Phase 5 field-metadata tests did not pass.
goto :failed

:live_failed
echo FAILED: Controlled field metadata inventory did not complete.
echo Do not retry automatically. Send only the visible non-secret output to ChatGPT.
goto :failed

:failed
echo.
echo ============================================================
echo The Gate did not complete successfully.
echo Never send a password, token, field value, verification code, or device code.
echo Keep the MCP tunnel stopped.
echo ============================================================
pause
exit /b 1
