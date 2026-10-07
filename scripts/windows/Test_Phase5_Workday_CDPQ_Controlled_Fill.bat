@echo off
setlocal EnableExtensions EnableDelayedExpansion

set "REPO=%USERPROFILE%\Projects\Bank_Job_Reaseach"
set "BRANCH=phase5-playwright-acceptance-gates"
set "PYTHON=%REPO%\.venv\Scripts\python.exe"

echo ============================================================
echo Phase 5 CDPQ controlled My Information fill
echo Launcher version: 1
echo ============================================================
echo.
echo This Gate enters five verified profile values and checks readback.
echo It omits the unknown optional street field. It does not click
echo Continue, upload a CV, or submit an application.
echo Keep the MCP tunnel stopped while this Gate runs.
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
if not exist "%REPO%\runtime\phase5_cdpq_pilot_status.json" goto :missing_status
if not exist "%REPO%\runtime\phase5_workday_cdpq_field_metadata_inventory.json" goto :missing_metadata

echo [4/7] Running focused fill and orchestrator tests...
pushd "%REPO%"
"%PYTHON%" -m unittest tests.test_phase5_cdpq_controlled_fill tests.test_phase5_cdpq_pilot_orchestrator -v
if errorlevel 1 (
  popd
  goto :tests_failed
)

echo [5/7] Running the complete repository test suite...
"%PYTHON%" -m unittest discover -s tests -v
if errorlevel 1 (
  popd
  goto :tests_failed
)

echo [6/7] Checking that the approved checkpoint still matches...
"%PYTHON%" scripts\phase5_cdpq_pilot_orchestrator.py
if errorlevel 1 (
  popd
  goto :checkpoint_failed
)

echo [7/7] Starting the controlled CDPQ browser fill...
"%PYTHON%" scripts\phase5_workday_cdpq_controlled_fill.py
if errorlevel 1 (
  popd
  goto :live_failed
)
popd

echo.
echo ============================================================
echo COMPLETE: Controlled My Information field readback finished.
echo Review the next action above, especially any new Workday fields.
echo No Continue was clicked and no application was submitted.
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
:missing_status
echo FAILED: The successful CDPQ orchestrator report is missing.
goto :failed
:missing_metadata
echo FAILED: The successful field metadata report is missing.
goto :failed
:checkpoint_failed
echo FAILED: The candidate field classification has changed. No field was filled.
goto :failed
:tests_failed
echo FAILED: The test suite did not pass. No live field was filled.
goto :failed
:live_failed
echo FAILED: Controlled fill stopped. Do not retry automatically.
echo Send only the visible non-secret summary to ChatGPT.
goto :failed
:failed
echo.
echo ============================================================
echo The Gate did not complete successfully.
echo Never send a password, token, verification code, or field value.
echo Keep the MCP tunnel stopped.
echo ============================================================
pause
exit /b 1
