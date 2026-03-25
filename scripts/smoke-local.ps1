param(
  [string]$Image = 'edav-monitor-agent:local',
  [int]$Port = 8000,
  [int]$TimeoutSeconds = 120,
  [string]$AuthToken = ''
)

$ErrorActionPreference = 'Stop'
$containerName = 'edav-monitor-smoke'
$headers = @{}

if ($AuthToken) {
  $headers.Authorization = "Bearer $AuthToken"
}

try {
  docker rm -f $containerName *> $null
} catch {
  $global:LASTEXITCODE = 0
}
docker run -d --rm --name $containerName -p "${Port}:8000" $Image | Out-Null

try {
  $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
  $healthUrl = "http://localhost:$Port/health"
  $openApiUrl = "http://localhost:$Port/openapi.json"

  do {
    Start-Sleep -Seconds 2
    try {
      $health = Invoke-RestMethod -Uri $healthUrl -Headers $headers -Method Get
      if ($health.status -eq 'healthy') {
        break
      }
    } catch {
      if ((Get-Date) -gt $deadline) {
        throw
      }
    }
  } while ((Get-Date) -lt $deadline)

  if ((Get-Date) -ge $deadline) {
    throw "Timed out waiting for $healthUrl"
  }

  Invoke-RestMethod -Uri $healthUrl -Headers $headers -Method Get | Out-Null
  Invoke-RestMethod -Uri $openApiUrl -Headers $headers -Method Get | Out-Null
  Write-Host 'Smoke test passed.'
} finally {
  docker stop $containerName | Out-Null
}
