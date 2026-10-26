# TORENOVATE Website Preview

This guide explains how to open the TORENOVATE website on a Windows computer.
No coding knowledge is required.

## What you can view

The preview includes:

- the home page;
- renovation services and service details;
- project examples and project filters;
- the renovation process;
- the About page;
- the contact and quote-request preview;
- desktop and mobile layouts.

This is a local preview. The example projects and image placeholders are not
final customer content, and the quote form does not send or save information.

## What you need

You only need:

1. The TORENOVATE project folder.
2. Windows 10 or Windows 11.
3. A current **Node.js LTS** version from [nodejs.org](https://nodejs.org/).
4. An internet connection for the first installation.

You do **not** need Python, PostgreSQL, or the backend to view the website
preview.

## First-time setup

### 1. Prepare the project folder

If you received the project as a ZIP file, extract it first. Open the extracted
folder and make sure it contains a folder named `frontend`.

### 2. Open PowerShell in the project folder

In File Explorer:

1. Open the main TORENOVATE project folder.
2. Click the address bar at the top.
3. Type `powershell`.
4. Press **Enter**.

A blue or black PowerShell window will open in the correct folder.

### 3. Check Node.js

Copy and run:

```powershell
node --version
npm --version
```

If both commands show version numbers, continue to the next step.

If Windows says that `node` or `npm` is not recognized, install the current
Node.js LTS version, close PowerShell, and open it again.

### 4. Install and start the website

Copy these commands into PowerShell one line at a time:

```powershell
Set-Location .\frontend
npm ci
npm run dev
```

The first installation can take a few minutes. When the website is ready, the
terminal will show a local address, normally:

```text
http://localhost:3000
```

Open that address in Chrome, Edge, or Firefox.

Keep the PowerShell window open while viewing the website.

## Starting the website next time

For future previews, open PowerShell in the main project folder and run:

```powershell
Set-Location .\frontend
npm run dev
```

Then open:

```text
http://localhost:3000
```

You do not need to run `npm ci` every time. Run it again only after receiving an
updated copy of the project or when the project team asks you to.

## Stopping the website

Return to the PowerShell window and press:

```text
Ctrl + C
```

If PowerShell asks for confirmation, type `Y` and press **Enter**.

## Simple troubleshooting

### `node` or `npm` is not recognized

Install the current Node.js LTS version from [nodejs.org](https://nodejs.org/),
then close and reopen PowerShell.

### The website does not open

Wait until PowerShell says the website is ready. Keep PowerShell open, then
refresh the browser.

### Port 3000 is already in use

The terminal may automatically show another address such as:

```text
http://localhost:3001
```

Open the exact address shown in PowerShell.

### `npm ci` shows an error

Check that the internet connection is working and that a current Node.js LTS
version is installed. Run `npm ci` again. If it still fails, send the complete
PowerShell error or a screenshot to the project team.

### PowerShell shows package warnings

Warnings may not stop the local preview. Do not run automatic repair commands
such as `npm audit fix` unless the project team asks you to. If the final line
contains an error, send it to the project team.

## Important preview notes

- This preview runs only on your own computer.
- It is not the public production website.
- Project names, locations, descriptions, and images are currently examples.
- The quote form is a visual demonstration only.
- Do not enter real or sensitive customer information into the preview form.
- Final branding, photography, business details, legal text, and integrations
  will be completed in later phases.

<details>
<summary><strong>Developer-only setup and validation</strong></summary>

The project has separate frontend and backend applications:

```text
frontend/  Next.js public website
backend/   FastAPI API foundation
docs/      Architecture and project documentation
```

### Backend environment

The root `environment.yml` is the canonical backend environment.

```powershell
Set-Location 'F:\ali\work\torenovate\codebase'
conda env create --file environment.yml
conda env config vars set --name torenovate PYTHONNOUSERSITE=1
conda activate torenovate
Set-Location .\backend
Copy-Item .env.example .env
```

To update an existing environment:

```powershell
Set-Location 'F:\ali\work\torenovate\codebase'
conda env config vars set --name torenovate PYTHONNOUSERSITE=1
conda deactivate
conda activate torenovate
python -m pip install --upgrade -e "backend[dev]"
python -m pip check
```

Run the backend:

```powershell
conda activate torenovate
Set-Location 'F:\ali\work\torenovate\codebase\backend'
python -m uvicorn app.main:app --reload
```

Health endpoint:

```text
http://localhost:8000/api/v1/health
```

### Validation commands

```powershell
conda activate torenovate
Set-Location 'F:\ali\work\torenovate\codebase\backend'
python -m pytest
python -m ruff check app tests alembic

Set-Location '..\frontend'
npm ci
npm run lint
npm run typecheck
npm run build
npm run check:routes
```

Architecture and review details:

- [docs/architecture.md](docs/architecture.md)
- [docs/foundation-review.md](docs/foundation-review.md)

</details>
