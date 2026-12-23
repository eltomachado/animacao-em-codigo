# Animacao em codigo: instalador para Windows 10 e 11 (64 bits).
# Tudo fica em %USERPROFILE%\animacao-em-codigo. Sem acentos de proposito:
# o PowerShell 5 le errado arquivo com acento.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$aqui  = $PSScriptRoot
$base  = Join-Path $env:USERPROFILE 'animacao-em-codigo'
$claude = if ($env:CLAUDE_CONFIG_DIR) { $env:CLAUDE_CONFIG_DIR } else { Join-Path $env:USERPROFILE '.claude' }
$skill = Join-Path $claude 'skills\animacao-em-codigo'
$motor = '6f317821e63c1afcaac873d3973aebe5cab3b87d'
$voz   = 'https://huggingface.co/rhasspy/piper-voices/resolve/97f2183611472245675bc257b5849a85ad0e853e/pt/pt_BR/faber/medium'

function Passo($n, $texto) { Write-Host "`n[$n de 6] $texto" }
function Baixa($url, $destino) { Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $destino }
function Confere($oque) { if ($LASTEXITCODE -ne 0) { throw $oque } }

try {
    if (-not (Test-Path (Join-Path $aqui 'skill\SKILL.md'))) { throw 'descompacte o zip inteiro antes de instalar (botao direito, Extrair tudo)' }
    foreach ($d in 'bin', 'voz', 'historias', 'ferramentas', 'modelo', 'modelo-casa') { New-Item -ItemType Directory -Force (Join-Path $base $d) | Out-Null }
    $env:UV_UNMANAGED_INSTALL = Join-Path $base 'bin'
    $env:UV_CACHE_DIR = Join-Path $base '.cache'
    $env:UV_PYTHON_INSTALL_DIR = Join-Path $base 'bin\python'
    $env:UV_PYTHON_PREFERENCE = 'only-managed'
    $uv = Join-Path $base 'bin\uv.exe'
    $py = Join-Path $base 'motor\.venv\Scripts\python.exe'

    Passo 1 'Baixando o instalador de Python'
    if (-not (Test-Path $uv)) {
        $s = Join-Path $base 'bin\uv.ps1'
        Baixa 'https://astral.sh/uv/0.14.0/install.ps1' $s
        powershell -NoProfile -ExecutionPolicy Bypass -File $s
        if (-not (Test-Path $uv)) { throw 'o instalador de Python nao baixou' }
    }

    Passo 2 'Baixando o motor que desenha'
    $pasta = Join-Path $base 'motor'
    $marca = Join-Path $pasta '.versao'
    if (-not ((Test-Path $marca) -and ((Get-Content $marca -Raw).Trim() -eq $motor))) {
        if (Test-Path $pasta) { Rename-Item $pasta ('motor-antigo-' + (Get-Date -Format 'yyyyMMdd-HHmmss')) }
        $zip = Join-Path $base 'motor.zip'
        Baixa "https://github.com/nocodehack/animation-engine/archive/$motor.zip" $zip
        Expand-Archive -Path $zip -DestinationPath $base -Force
        Rename-Item (Join-Path $base "animation-engine-$motor") 'motor'
        Remove-Item $zip
        Set-Content -Path $marca -Value $motor -Encoding ASCII
    }

    Passo 3 'Instalando as bibliotecas (e a parte mais demorada)'
    if (-not (Test-Path $py)) { & $uv venv -q --python 3.12 (Join-Path $pasta '.venv'); Confere 'nao criei o Python' }
    & $uv pip install --python $py --only-binary :all: -r (Join-Path $aqui 'ferramentas\bibliotecas.txt'); Confere 'as bibliotecas nao instalaram'

    Passo 4 'Baixando a voz em portugues (63 MB)'
    $onnx = Join-Path $base 'voz\pt_BR-faber-medium.onnx'
    if (-not (Test-Path $onnx)) {
        $tmp = Join-Path $base 'voz\baixando'
        Baixa "$voz/pt_BR-faber-medium.onnx" $tmp
        if ((Get-FileHash $tmp -Algorithm SHA256).Hash -ne '75e913eb463db0b6ac7ddf68d3e4c9ac19ace36dc3b710a81039b448352b8ffc') { throw 'a voz baixou incompleta, rode de novo' }
        Move-Item $tmp $onnx
    }
    Baixa "$voz/pt_BR-faber-medium.onnx.json" "$onnx.json"

    Passo 5 'Ligando no Claude Code'
    New-Item -ItemType Directory -Force $skill | Out-Null
    Copy-Item (Join-Path $aqui 'skill\SKILL.md') $skill -Force
    Copy-Item (Join-Path $aqui 'ferramentas\*') (Join-Path $base 'ferramentas') -Force
    Copy-Item (Join-Path $aqui 'modelo\*') (Join-Path $base 'modelo') -Force
    Copy-Item (Join-Path $aqui 'modelo-casa\*') (Join-Path $base 'modelo-casa') -Force
    Copy-Item (Join-Path $aqui 'LICENCAS.txt') $base -Force

    Passo 6 'Testando'
    $env:PYTHONUTF8 = '1'
    $teste = Join-Path $base '.teste'
    & $py (Join-Path $base 'ferramentas\gerar-voz.py') $teste 'Oi. Tudo certo por aqui.' | Out-Null; Confere 'a voz nao funcionou'
    Write-Host 'OK    voz'
    Remove-Item -Recurse -Force $teste
    if (Test-Path $env:UV_CACHE_DIR) { Remove-Item -Recurse -Force $env:UV_CACHE_DIR }
    Set-Location $pasta
    & $py -m engine doctor; Confere 'o teste da maquina nao passou, veja a linha FAIL acima'
    & $py -m engine still (Join-Path $base 'modelo') --at 2 | Out-Null; Confere 'o desenho de teste nao saiu'
    Write-Host "OK    desenho: $base\modelo\out\grid.jpg"
    Write-Host "`nPRONTO.`nSe foi o Claude que instalou: continue na mesma conversa.`nSe voce instalou na mao: feche e abra o Claude Code e conte a sua historia.`n"
} catch {
    Write-Host "`nPAROU: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host 'Copie esta tela inteira e cole no Claude Code. Ele te ajuda a resolver.'
    exit 1
}
