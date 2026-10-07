@echo off
setlocal EnableExtensions EnableDelayedExpansion

set "REPO=%USERPROFILE%\Projects\Bank_Job_Reaseach"
set "BRANCH=phase5-playwright-acceptance-gates"
set "PYTHON=%REPO%\.venv\Scripts\python.exe"

echo ============================================================
echo Phase 5 CDPQ one-session pilot
echo Launcher version: 2 - headless required
echo ============================================================
echo.
echo This reusable launcher updates the Phase 5 code and runs the
echo Workday pilot in one headless browser session. It may enter the
echo verified My Information answers, save that intermediate stage,
echo and inventory My Experience. It never uploads a CV or submits.
echo A CAPTCHA or verification challenge stops for headed handoff.
echo Keep the MCP tunnel stopped.
echo.

echo [1/5] Verifying the local repository...
if not exist "%REPO%\.git" goto :missing_repo
if not exist "%PYTHON%" goto :missing_python
set "DIRTY="
for /f "delims=" %%L in ('git -C "%REPO%" status --porcelain --untracked-files^=no 2^>nul') do set "DIRTY=1"
if defined DIRTY goto :dirty_repo

echo [2/5] Updating the dedicated Phase 5 branch...
git -C "%REPO%" fetch origin "%BRANCH%" || goto :git_failed
git -C "%REPO%" switch "%BRANCH%" || goto :git_failed
git -C "%REPO%" pull --ff-only origin "%BRANCH%" || goto :git_failed

echo [3/5] Installing the repository in the existing virtual environment...
"%PYTHON%" -m pip install -e "%REPO%" || goto :tests_failed
if not exist "%REPO%\runtime\phase5_cdpq_pilot_status.json" goto :missing_checkpoint
if not exist "%REPO%\runtime\phase5_workday_cdpq_field_drift_diagnostic.json" goto :missing_diagnostic

echo [4/5] Running the focused and complete acceptance suites...
pushd "%REPO%"
"%PYTHON%" -m unittest tests.test_phase5_cdpq_controlled_fill tests.test_phase5_cdpq_pilot_orchestrator -v
if errorlevel 1 (
  popd
  goto :tests_failed
)
"%PYTHON%" -m unittest discover -s tests -v
if errorlevel 1 (
  popd
  goto :tests_failed
)

echo [5/5] Running the controlled one-session pilot...
"%PYTHON%" scripts\phase5_workday_cdpq_controlled_fill.py --advance-one-stage --headless
if errorlevel 1 (
  popd
  goto :pilot_failed
)
popd

echo.
echo ============================================================
echo COMPLETE: One-session CDPQ pilot reached its reported checkpoint.
echo Review the status and next action above.
echo No CV was uploaded and no application was submitted.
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
:missing_checkpoint
echo FAILED: The prepared field checkpoint is missing.
goto :failed
:missing_diagnostic
echo FAILED: The compatible read-only diagnostic is missing.
goto :failed
:dirty_repo
echo FAILED: The repository contains modified tracked files.
echo No file was overwritten. Preserve or commit those changes before retrying.
goto :failed
:git_failed
echo FAILED: Git could not fast-forward the Phase 5 branch.
goto :failed
:tests_failed
echo FAILED: A test did not pass. No live form was filled.
goto :failed
:pilot_failed
echo FAILED: The one-session pilot stopped at a real uncertainty.
echo Do not retry automatically. Send only the safe visible summary to ChatGPT.
goto :failed
:failed
echo.
echo ============================================================
echo This run did not complete. Never send credentials, tokens,
echo verification material, or form values to ChatGPT.
echo Keep the MCP tunnel stopped.
echo ============================================================
pause
exit /b 1
