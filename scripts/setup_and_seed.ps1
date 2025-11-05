# Windows setup and seed script for NHWDS project
# Usage:
#   - Open PowerShell in the project root
#   - Run: .\scripts\setup_and_seed.ps1 -Py "python" -CreateSuperuser -AdminUsername "admin" -AdminEmail "admin@example.com" -AdminPassword "admin123"
#   - Omit -CreateSuperuser to skip superuser creation
#
# Parameters
param(
    [string]$Py = "python",
    [switch]$CreateSuperuser,
    [string]$AdminUsername = "admin",
    [string]$AdminEmail = "admin@example.com",
    [string]$AdminPassword = "admin123"
)

$ErrorActionPreference = "Stop"

function Ensure-Venv {
    if (-not (Test-Path ".venv")) {
        Write-Host "[INFO] Creating virtual environment (.venv)" -ForegroundColor Cyan
        & $Py -m venv .venv
    }
    Write-Host "[INFO] Activating virtual environment" -ForegroundColor Cyan
    $venvActivate = Join-Path ".venv" "Scripts\Activate.ps1"
    . $venvActivate
}

function Ensure-EnvFile {
    $envPath = ".env"
    if (-not (Test-Path $envPath)) {
        Write-Host "[INFO] Creating .env file with defaults" -ForegroundColor Cyan
        @(
            "# Django settings",
            "SECRET_KEY=$( [guid]::NewGuid().ToString() )",
            "DEBUG=True",
            "ALLOWED_HOSTS=localhost,127.0.0.1,testserver"
        ) | Out-File -FilePath $envPath -Encoding UTF8 -Force
    } else {
        Write-Host "[INFO] .env already exists (skipping)" -ForegroundColor DarkYellow
    }
}

function Install-Requirements {
    Write-Host "[INFO] Upgrading pip" -ForegroundColor Cyan
    & $Py -m pip install --upgrade pip
    Write-Host "[INFO] Installing requirements" -ForegroundColor Cyan
    & $Py -m pip install -r requirements.txt
}

function Run-Migrations {
    Write-Host "[INFO] Applying migrations" -ForegroundColor Cyan
    & $Py manage.py migrate --noinput
}

function Create-Superuser {
    param(
        [string]$Username,
        [string]$Email,
        [string]$Password
    )
    Write-Host "[INFO] Creating superuser ($Username) if missing" -ForegroundColor Cyan
    $env:DJANGO_SUPERUSER_USERNAME = $Username
    $env:DJANGO_SUPERUSER_EMAIL = $Email
    $env:DJANGO_SUPERUSER_PASSWORD = $Password
    try {
        & $Py manage.py createsuperuser --noinput | Out-Null
    } catch {
        Write-Host "[WARN] createsuperuser may already exist or failed; continuing" -ForegroundColor DarkYellow
    }
}

function Load-DummyData {
    Write-Host "[INFO] Loading sample/dummy data via management command" -ForegroundColor Cyan
    & $Py manage.py load_sample_data
}

# Main
try {
    Ensure-Venv
    Ensure-EnvFile
    Install-Requirements
    Run-Migrations

    if ($CreateSuperuser) {
        Create-Superuser -Username $AdminUsername -Email $AdminEmail -Password $AdminPassword
    }

    Load-DummyData

    Write-Host "[SUCCESS] Setup and seed complete. You can now run the server:" -ForegroundColor Green
    Write-Host "         .venv\\Scripts\\Activate.ps1" -ForegroundColor Green
    Write-Host "         python manage.py runserver" -ForegroundColor Green
}
catch {
    Write-Error "[ERROR] $_"
    exit 1
}
