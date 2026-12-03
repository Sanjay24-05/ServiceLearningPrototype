# Slide Proof

Local tool that checks .pptx slide layouts for blind screen-reader users
(NVDA). Your files stay on this computer.

## Set up once (Windows, PowerShell)

Slide Proof needs **Python 3.12**. Newer versions such as 3.14 are not
supported yet, because some of the packages it uses are not available for
them. Run these commands in the project folder (`E:\ServiceLearning`):

1. Check that Python 3.12 is installed: `py -0p` should list `-V:3.12`.
   If it doesn't, install Python 3.12 from python.org.
2. Create the project's own Python environment in a folder called `.venv`:

   ```powershell
   py -3.12 -m venv .venv
   ```

3. Install the packages into it:

   ```powershell
   .venv\Scripts\python -m pip install -r requirements.txt
   ```

4. Install **LibreOffice 7.6 or later**. Slide Proof uses it to draw the
   slides for the overflow, small-text, contrast and hidden-content checks.
   Without it, those checks are skipped. If LibreOffice is installed somewhere
   unusual, set `SOFFICE_PATH` to the full path of `soffice.exe`.
5. Optionally, install the fonts **Carlito, Caladea, Liberation Sans and
   Liberation Serif**, so text measurements match PowerPoint.

## Start Slide Proof

From the project folder:

```powershell
.venv\Scripts\python -m slideproof
```

It starts at http://127.0.0.1:8765/ and opens in your browser. Leave the
PowerShell window open while you use it; press Ctrl+C there to stop it.

Uploaded decks and corrected copies are kept in `%TEMP%\slideproof` while you
work. That folder is cleared each time Slide Proof starts.

To type just `python` instead, activate the environment first, once per
PowerShell window:

```powershell
.venv\Scripts\Activate.ps1
python -m slideproof
```

If PowerShell says running scripts is disabled, use the
`.venv\Scripts\python` form above instead. It needs no activation.

### "No module named 'uvicorn'" (or another package)

That means `python` started a different Python, not the project's own
environment. Use `.venv\Scripts\python -m slideproof`. If `.venv` does not
exist yet, follow **Set up once** above.

## Use it with NVDA

NVDA is free from https://www.nvaccess.org/. The NV Access user guide
explains the keys. On the start page, choose a .pptx file and press
"Check slides", or press "Try the demo presentation". The report is built for
heading navigation: press H to move between findings.

## Test

```powershell
.venv\Scripts\python -m pytest
```

The full run takes about 10 minutes. Tests marked `soffice` need LibreOffice.
The accessibility tests drive Microsoft Edge through Playwright.
