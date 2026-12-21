<#
.SYNOPSIS
    음성 비서를 실행한다. (Windows PowerShell 5.1 이상)

.DESCRIPTION
    처음 실행하면 이 폴더에 .venv 가상환경을 만들고 requirements.txt의 패키지를 설치한다.
    다음부터는 requirements.txt가 바뀌었을 때만 다시 설치하고 바로 앱을 실행한다.

.PARAMETER Test
    앱 대신 tests 폴더의 테스트를 실행한다.

.EXAMPLE
    ./run.ps1

.EXAMPLE
    ./run.ps1 -Test
#>
[CmdletBinding()]
param(
    [switch]$Test
)

Set-StrictMode -Version Latest
# 외부 프로그램(python, pip)은 종료 코드로 성공 여부를 본다.
# 5.1에서 'Stop'으로 두면 pip 경고처럼 stderr에 쓰는 것만으로도 멈출 수 있어서 기본값 'Continue'를 쓴다.
$ErrorActionPreference = 'Continue'

$MinPython = [version]'3.11'
$ProjectDir = $PSScriptRoot
$VenvDir = Join-Path $ProjectDir '.venv'
$VenvPython = Join-Path $VenvDir 'Scripts\python.exe'
$Requirements = Join-Path $ProjectDir 'requirements.txt'
$InstalledStamp = Join-Path $VenvDir 'requirements.sha256'

function Write-Step([string]$Message) {
    Write-Host "[run.ps1] $Message" -ForegroundColor Cyan
}

function Find-BasePython {
    # $MinPython 이상인 파이썬을 찾는다. py 런처를 먼저 보고, 없으면 PATH의 python을 본다.
    $check = "import sys; sys.exit(0 if sys.version_info >= ($($MinPython.Major), $($MinPython.Minor)) else 1)"
    $candidates = @(
        @{ Exe = 'py'; Args = @('-3') },
        @{ Exe = 'python'; Args = @() }
    )
    foreach ($candidate in $candidates) {
        if (-not (Get-Command $candidate.Exe -ErrorAction SilentlyContinue)) { continue }
        & $candidate.Exe @($candidate.Args + @('-c', $check)) 2>$null | Out-Null
        if ($LASTEXITCODE -eq 0) { return $candidate }
    }
    return $null
}

$exitCode = 1
Push-Location $ProjectDir
try {
    # 1) 가상환경: 없을 때만 만든다.
    if (-not (Test-Path $VenvPython)) {
        $base = Find-BasePython
        if ($null -eq $base) {
            throw ("Python $MinPython 이상을 찾지 못했습니다. " +
                "https://www.python.org/downloads/ 에서 설치할 때 'Add python.exe to PATH'를 켜고, 새 PowerShell 창에서 다시 실행해 주세요.")
        }
        Write-Step '처음 실행이라 가상환경(.venv)을 만듭니다.'
        & $base.Exe @($base.Args + @('-m', 'venv', $VenvDir))
        if ($LASTEXITCODE -ne 0) { throw '가상환경을 만들지 못했습니다.' }
    }

    # 2) 의존성: requirements.txt가 바뀌었을 때만 설치한다.
    $wanted = (Get-FileHash -Algorithm SHA256 -Path $Requirements -ErrorAction Stop).Hash
    $installed = ''
    if (Test-Path $InstalledStamp) { $installed = "$(Get-Content -Path $InstalledStamp -Raw)".Trim() }
    if ($wanted -ne $installed) {
        Write-Step '패키지를 설치합니다. (requirements.txt)'
        & $VenvPython -m pip install --quiet --disable-pip-version-check -r $Requirements
        if ($LASTEXITCODE -ne 0) { throw '패키지를 설치하지 못했습니다. 인터넷 연결을 확인하고 다시 실행해 주세요.' }
        Set-Content -Path $InstalledStamp -Value $wanted -Encoding Ascii -ErrorAction Stop
    }

    # 3) 실행: 함수로 감싸지 않고 여기서 바로 불러야 입력 루프가 콘솔에 그대로 붙는다.
    if ($Test) {
        & $VenvPython -m unittest discover -s tests -v
    }
    else {
        & $VenvPython -m voice_assistant
    }
    $exitCode = $LASTEXITCODE
}
catch {
    Write-Host "[run.ps1] $($_.Exception.Message)" -ForegroundColor Red
    $exitCode = 1
}
finally {
    Pop-Location
}
exit $exitCode
