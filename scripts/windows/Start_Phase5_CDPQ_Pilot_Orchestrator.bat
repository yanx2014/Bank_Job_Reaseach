@echo off
setlocal EnableExtensions EnableDelayedExpansion

set "REPO=%USERPROFILE%\Projects\Bank_Job_Reaseach"
set "BRANCH=phase5-playwright-acceptance-gates"
set "PYTHON=%REPO%\.venv\Scripts\python.exe"

echo ============================================================
echo Phase 5 CDPQ resumable pilot orchestrator
echo Launcher version: 1
echo ============================================================
echo.
echo This runner reuses successful local Gate reports and classifies fields.
echo It does not rerun completed browser Gates, read field values, fill the
echo form, upload a CV, or submit an application.
echo Keep the MCP tunnel stopped while this runner is active.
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

echo [3/5] Installing the repository in the existing virtual environment...
"%PYTHON%" -m pip install -e "%REPO%" || goto :tests_failed

echo [4/5] Running the focused orchestrator tests...
pushd "%REPO%"
"%PYTHON%" -m unittest tests.test_phase5_cdpq_pilot_orchestrator -v
if errorlevel 1 (
  popd
  goto :tests_failed
)

echo [5/5] Resuming from the latest successful checkpoints...
"%PYTHON%" scripts\phase5_cdpq_pilot_orchestrator.py
if errorlevel 1 (
  popd
  goto :orchestrator_blocked
)
popd

echo.
echo ============================================================
echo SUCCESS: The Phase 5 CDPQ pilot checkpoint was consolidated.
echo Completed Gates were reused instead of rerun.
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

:tests_failed
echo FAILED: The focused orchestrator tests did not pass.
goto :failed

:orchestrator_blocked
echo BLOCKED: The orchestrator stopped safely at a real precondition.
echo Send only the visible non-secret summary to ChatGPT.
goto :failed

:failed
echo.
echo ============================================================
echo The orchestrator did not complete successfully.
echo Never send a password, token, field value, verification code, or device code.
echo Keep the MCP tunnel stopped.
echo ============================================================
pause
exit /b 1
