param(
  [string]$Tag = 'edav-monitor-agent:local',
  [string]$Context = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path,
  [string]$Dockerfile = (Join-Path (Resolve-Path (Join-Path $PSScriptRoot '..')).Path 'Dockerfile')
)

$ErrorActionPreference = 'Stop'

docker build -t $Tag -f $Dockerfile $Context
