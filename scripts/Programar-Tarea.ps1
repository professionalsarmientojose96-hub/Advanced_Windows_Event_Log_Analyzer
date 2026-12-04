<#
.SYNOPSIS
    Programa AWELA para generar un reporte diario con el Programador de tareas de Windows.

.DESCRIPTION
    Crea (o reemplaza) la tarea "AWELA - Reporte diario", que todos los días a la hora indicada
    ejecuta:  python main.py reporte --dias 1
    Los reportes quedan en salidas\ (anonimizados; no se suben a GitHub).

    Con -ConAdmin la tarea corre con privilegios elevados para incluir el log Security
    (inicios de sesión, cuentas nuevas...). Para crearla así hay que abrir PowerShell como
    administrador.

.PARAMETER Hora
    Hora del día, formato HH:mm. Por defecto 09:00.

.PARAMETER Dias
    Cuántos días revisa cada reporte. Por defecto 1.

.PARAMETER ConAdmin
    Ejecutar con privilegios elevados para leer el log Security.

.PARAMETER Quitar
    Borra la tarea programada.

.EXAMPLE
    .\scripts\Programar-Tarea.ps1
    .\scripts\Programar-Tarea.ps1 -Hora 20:30 -ConAdmin
    .\scripts\Programar-Tarea.ps1 -Quitar
#>
[CmdletBinding()]
param(
    [ValidatePattern('^\d{1,2}:\d{2}$')]
    [string]$Hora = "09:00",
    [ValidateRange(1, 365)]
    [int]$Dias = 1,
    [switch]$ConAdmin,
    [switch]$Quitar
)

$ErrorActionPreference = "Stop"
$NombreTarea = "AWELA - Reporte diario"

if ($Quitar) {
    if (Get-ScheduledTask -TaskName $NombreTarea -ErrorAction SilentlyContinue) {
        Unregister-ScheduledTask -TaskName $NombreTarea -Confirm:$false
        Write-Host "Tarea '$NombreTarea' eliminada." -ForegroundColor Green
    } else {
        Write-Host "No existe la tarea '$NombreTarea'."
    }
    return
}

$Proyecto = Split-Path -Parent $PSScriptRoot
$Main = Join-Path $Proyecto "main.py"
if (-not (Test-Path $Main)) { throw "No encontré main.py en $Proyecto" }

# Ruta completa de Python: el Programador de tareas no carga el PATH de la sesión
$Python = (Get-Command python -ErrorAction SilentlyContinue).Source
if (-not $Python -or $Python -like "*WindowsApps*") {
    $Python = (Get-Command py -ErrorAction SilentlyContinue).Source
}
if (-not $Python) { throw "No encontré Python. Ejecuta primero .\scripts\Install.ps1" }

$EsAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()
           ).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if ($ConAdmin -and -not $EsAdmin) {
    throw "Para -ConAdmin abre PowerShell como administrador y vuelve a ejecutar el script."
}

$Argumentos = "`"$Main`" reporte --dias $Dias"
$Accion = New-ScheduledTaskAction -Execute $Python -Argument $Argumentos -WorkingDirectory $Proyecto
$Disparador = New-ScheduledTaskTrigger -Daily -At $Hora
$Ajustes = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 30)
$Nivel = if ($ConAdmin) { "Highest" } else { "Limited" }
$Principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" `
    -LogonType Interactive -RunLevel $Nivel

Register-ScheduledTask -TaskName $NombreTarea -Action $Accion -Trigger $Disparador `
    -Settings $Ajustes -Principal $Principal `
    -Description "Genera el reporte diario de AWELA en $Proyecto\salidas" -Force | Out-Null

Write-Host ""
Write-Host "Tarea '$NombreTarea' programada todos los días a las $Hora." -ForegroundColor Green
Write-Host "  Comando : $Python $Argumentos"
Write-Host "  Reportes: $Proyecto\salidas"
if (-not $ConAdmin) {
    Write-Host "  Sin -ConAdmin el reporte no incluye el log Security." -ForegroundColor Yellow
}
Write-Host ""
Write-Host "Probarla ahora : Start-ScheduledTask -TaskName '$NombreTarea'"
Write-Host "Quitarla       : .\scripts\Programar-Tarea.ps1 -Quitar"
