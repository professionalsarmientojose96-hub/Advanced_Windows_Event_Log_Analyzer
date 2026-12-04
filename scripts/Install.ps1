<#
.SYNOPSIS
    Instala lo necesario para Windows_Event_Logs_PY: Python (si falta) y las
    dependencias de requirements.txt.

.DESCRIPTION
    1. Busca un Python que funcione (el lanzador "py" o "python").
    2. Si no hay, lo instala con winget y recarga el PATH en esta misma ventana.
    3. Instala las dependencias con pip.
    4. Con -Ejecutar, corre el análisis al terminar.

    No necesita permisos de administrador. Solo para leer el log Security
    hay que ejecutar main.py desde una terminal de administrador.

.EXAMPLE
    .\scripts\Install.ps1
    .\scripts\Install.ps1 -Ejecutar
#>
param(
    [switch]$Ejecutar
)

$ErrorActionPreference = 'Stop'
$raiz = Split-Path -Parent $PSScriptRoot   # carpeta del proyecto

function Find-Python {
    # "python" puede ser el atajo de la Microsoft Store que no es un Python real,
    # así que se prueba que de verdad ejecute código antes de aceptarlo.
    # Primero "python" (lo que la persona escribe normalmente) y luego "py".
    foreach ($cmd in @('python', 'py')) {
        if (Get-Command $cmd -ErrorAction SilentlyContinue) {
            & $cmd -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" 2>$null
            if ($LASTEXITCODE -eq 0) { return $cmd }
        }
    }
    return $null
}

function Update-SessionPath {
    # winget agrega Python al PATH del sistema, pero esta ventana no lo ve
    # hasta recargarlo desde el registro.
    $maquina = [Environment]::GetEnvironmentVariable('Path', 'Machine')
    $usuario = [Environment]::GetEnvironmentVariable('Path', 'User')
    $env:Path = "$maquina;$usuario"
}

Write-Host "== Windows_Event_Logs_PY: instalación ==" -ForegroundColor Cyan

$python = Find-Python
if (-not $python) {
    Write-Host "No se encontró Python. Instalando con winget..." -ForegroundColor Yellow
    winget install -e --id Python.Python.3.14 --accept-package-agreements --accept-source-agreements
    Update-SessionPath
    $python = Find-Python
    if (-not $python) {
        Write-Host "Python se instaló pero esta ventana todavía no lo encuentra." -ForegroundColor Red
        Write-Host "Cierra la terminal, abre una nueva y vuelve a ejecutar este script."
        exit 1
    }
}
Write-Host "Python encontrado: $(& $python --version)" -ForegroundColor Green

Write-Host "Instalando dependencias..."
& $python -m pip install --upgrade --quiet --no-warn-script-location -r (Join-Path $raiz 'requirements.txt')
if ($LASTEXITCODE -ne 0) {
    Write-Host "Falló la instalación de dependencias." -ForegroundColor Red
    exit 1
}
Write-Host "Dependencias instaladas." -ForegroundColor Green

if ($Ejecutar) {
    & $python (Join-Path $raiz 'main.py')
} else {
    Write-Host "`nListo. Para revisar los eventos:" -ForegroundColor Cyan
    Write-Host "    $python main.py"
    Write-Host "    $python main.py --help"
}
