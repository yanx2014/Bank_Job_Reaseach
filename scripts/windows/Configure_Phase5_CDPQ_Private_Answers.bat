@echo off
setlocal EnableExtensions EnableDelayedExpansion

set "REPO=%USERPROFILE%\Projects\Bank_Job_Reaseach"
set "BRANCH=phase5-playwright-acceptance-gates"
set "PYTHON=%REPO%\.venv\Scripts\python.exe"

echo ============================================================
echo Phase 5 CDPQ secure private-answer setup
echo Launcher version: 1
echo ============================================================
echo.
echo This assistant asks for each unresolved form answer once.
echo Values are hidden and stored in Windows Credential Manager.
echo Only non-secret references are written to Git-ignored runtime CSV files.
echo It does not access Workday, Outlook, 1Password, or the MCP tunnel.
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

echo [3/5] Installing the secure local dependencies...
"%PYTHON%" -m pip install -e "%REPO%[auth]" || goto :tests_failed

echo [4/5] Running focused private-answer tests...
pushd "%REPO%"
"%PYTHON%" -m unittest tests.test_phase5_cdpq_private_answer_setup tests.test_phase5_cdpq_pilot_orchestrator -v
if errorlevel 1 (
  popd
  goto :tests_failed
)

echo [5/5] Configuring unresolved answers securely...
"%PYTHON%" scripts\phase5_cdpq_private_answer_setup.py
if errorlevel 1 (
  popd
  goto :setup_failed
)
popd

echo.
echo ============================================================
echo SUCCESS: Private answers were configured securely.
echo Rerun the CDPQ pilot orchestrator to validate the checkpoint.
echo No ATS website was accessed and no application was submitted.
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
echo FAILED: The focused secure-answer tests did not pass.
goto :failed

:setup_failed
echo FAILED: Secure private-answer setup did not complete.
goto :failed

:failed
echo.
echo ============================================================
echo Never paste a personal answer, password, token, code, or secret into ChatGPT.
echo Keep the MCP tunnel stopped.
echo ============================================================
pause
exit /b 1
