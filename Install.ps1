# Script de instalacion 
# Correr como administrador por las instalaciones

while ($true) {

$ubicacionesDeProg = @(
    "HKLM:\SOFTWARE\MICROSOFT\Windows\CurrentVersion\Uninstall\*",
    "HKLM:\SOFTWARE\Wow6432Node\MICROSOFT\Windows\CurrentVersion\Uninstall\*",
    "HKCU:\SOFTWARE\MICROSOFT\Windows\CurrentVersion\Uninstall\*"
)
$programasInstalados = foreach($path in $ubicacionesDeProg){
    Get-ItemProperty $path | Where-Object { $_.DisplayName } | Select-Object `
        @{Name='Nombre'; Expression={$_.DisplayName}}, `
        @{Name='Version'; Expression={$_.DisplayVersion}}, `
        @{Name='Dueño'; Expression={$_.Publisher}}, `
        @{Name='FechaInstalacion'; Expression={$_.InstallDate}}
}

$programasInstalados | Export-Csv -Path '.\programas.csv' -NoTypeInformation -Encoding UTF8

$encontrado = Select-String -Path ".\programas.csv" -Pattern "python" -Quiet -CaseInsensitive

    if ($encontrado) {
        pip install pywin32
        python .\WindowsEventLogHandle.py 
        exit
    }
    else{
        winget install -e --id Python.Python.3.14
        python --version
        continue
    }
}