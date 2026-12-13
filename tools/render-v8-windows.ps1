param([string]$Blender = "", [string]$Python = "python")
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
function Check-Exit { if ($LASTEXITCODE -ne 0) { throw "Command failed: $LASTEXITCODE" } }
if (!$Blender) {
  $cmd=Get-Command blender -ErrorAction SilentlyContinue
  if ($cmd) { $Blender=$cmd.Source } else {
    $Blender=Get-ChildItem "$env:ProgramFiles\Blender Foundation" -Filter blender.exe -Recurse -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | Select-Object -First 1 -ExpandProperty FullName
  }
}
if (!$Blender -or !(Test-Path $Blender)) { throw "Install Blender or pass -Blender with its executable path." }
Get-Command ffmpeg,ffprobe,nvidia-smi -ErrorAction Stop | Out-Null
& nvidia-smi; Check-Exit
Remove-Item Env:LIBGL_ALWAYS_SOFTWARE -ErrorAction SilentlyContinue
$env:STUDYGRAM_BOLD_FONT="$env:WINDIR\Fonts\arialbd.ttf"
$env:STUDYGRAM_REGULAR_FONT="$env:WINDIR\Fonts\arial.ttf"
& $Python -m venv .studygram-render-venv; Check-Exit
$py=Join-Path (Get-Location) '.studygram-render-venv\Scripts\python.exe'
& $py -m pip install "kokoro==0.9.4" soundfile numpy pillow; Check-Exit
New-Item -ItemType Directory -Force cinematic-output | Out-Null
& $py cinematic-v8/audio.py; Check-Exit
if (!(Test-Path cinematic-output/ear.glb)) {
  Invoke-WebRequest -Uri 'https://files.innerscene.com/library/ear-anatomy-model-6b89b9e8/2694f4b0815e66473c60/ear-anatomy-model.glb' -OutFile cinematic-output/ear.glb
}
& $Blender -b --python-exit-code 1 --python-expr "import numpy, gpu; print('GPU:', gpu.platform.renderer_get())"; Check-Exit
$env:PART='0'; $env:PARTS='1'
foreach ($shot in 0..4) {
  $env:SHOT="$shot"
  & $Blender -b --python-exit-code 1 -P cinematic-v8/render.py; Check-Exit
}
& $py cinematic-v8/compose.py; Check-Exit
Write-Host "Validated output: cinematic-output/cinematic-ear-v8.mp4"
