<#
.SYNOPSIS
    Creates Azure DevOps work items from a JSON definition file.

.DESCRIPTION
    Reads a JSON file containing user stories and tasks, then creates them
    in Azure DevOps using the REST API with Windows/NTLM authentication.
    No PAT or Azure CLI login required — uses your domain credentials.

.PARAMETER DefinitionFile
    Path to the JSON file containing work item definitions.

.PARAMETER WhatIf
    Preview what would be created without making any API calls.

.EXAMPLE
    # Create work items from a definition file
    .\scripts\ado-create-workitems.ps1 -DefinitionFile .\scripts\ado-definitions\my-feature.json

    # Preview without creating
    .\scripts\ado-create-workitems.ps1 -DefinitionFile .\scripts\ado-definitions\my-feature.json -WhatIf

.NOTES
    Auth: Windows/NTLM (uses -UseDefaultCredentials)
    Server: CDC Azure DevOps Server (devops.cdc.gov)
    Team members can use this script directly — no extra setup needed.
#>
param(
    [Parameter(Mandatory)][string]$DefinitionFile,
    [switch]$WhatIf
)

$ErrorActionPreference = "Stop"

# --- Load definition ---
if (-not (Test-Path $DefinitionFile)) { Write-Error "File not found: $DefinitionFile"; exit 1 }
$def = Get-Content $DefinitionFile -Raw | ConvertFrom-Json

# --- Defaults (can be overridden per-file) ---
$org     = if ($def.org)       { $def.org }       else { "https://devops.cdc.gov/OCIO-Collection" }
$project = if ($def.project)   { $def.project }   else { "Enterprise Data Analytics and Visualization (OTH-EDAV)" }
$area    = if ($def.area)      { $def.area }      else { "Enterprise Data Analytics and Visualization (OTH-EDAV)\Platform Team\Integration Team" }
$iter    = if ($def.iteration) { $def.iteration } else { "Enterprise Data Analytics and Visualization (OTH-EDAV)\FY2026 Platform\FY2026 Q3" }

$projEnc = [uri]::EscapeDataString($project)
$baseUrl = "$org/$projEnc/_apis/wit/workitems"

# --- API helper ---
function Invoke-ADO($method, $url, $body) {
    $bytes = [System.Text.Encoding]::UTF8.GetBytes($body)
    $r = Invoke-WebRequest -Uri $url -Method $method -UseDefaultCredentials -UseBasicParsing `
        -ContentType "application/json-patch+json" -Body $bytes
    return ($r.Content | ConvertFrom-Json)
}

function New-WorkItem($type, $title, $description, $acceptanceCriteria, $parentId, $storyPoints) {
    $ops = @()
    $ops += ,@{ op="add"; path="/fields/System.Title"; value=$title }
    $ops += ,@{ op="add"; path="/fields/System.AreaPath"; value=$area }
    $ops += ,@{ op="add"; path="/fields/System.IterationPath"; value=$iter }
    if ($description)        { $ops += ,@{ op="add"; path="/fields/System.Description"; value=$description } }
    if ($acceptanceCriteria) { $ops += ,@{ op="add"; path="/fields/Microsoft.VSTS.Common.AcceptanceCriteria"; value=$acceptanceCriteria } }
    if ($storyPoints)        { $ops += ,@{ op="add"; path="/fields/Microsoft.VSTS.Scheduling.StoryPoints"; value=$storyPoints } }
    if ($parentId)           { $ops += ,@{ op="add"; path="/relations/-"; value=@{ rel="System.LinkTypes.Hierarchy-Reverse"; url="$org/_apis/wit/workItems/$parentId" } } }

    $json = ConvertTo-Json $ops -Depth 5 -Compress
    $enc  = [uri]::EscapeDataString($type)
    $url  = "$baseUrl/`$$($enc)?api-version=7.1"

    if ($WhatIf) {
        Write-Host "  [WhatIf] Would create ${type}: $title" -ForegroundColor DarkYellow
        return "dry-run"
    }

    $result = Invoke-ADO "Post" $url $json
    Write-Host "  Created $type #$($result.id) - $title" -ForegroundColor Green
    return $result.id
}

# --- Connectivity test ---
if (-not $WhatIf) {
    Write-Host "Testing connectivity..." -ForegroundColor DarkGray
    try {
        $testUrl = "$org/$projEnc/_apis/projects?api-version=7.1"
        Invoke-WebRequest -Uri $testUrl -UseDefaultCredentials -UseBasicParsing | Out-Null
        Write-Host "Connected to $org" -ForegroundColor DarkGray
    } catch {
        Write-Error "Cannot connect to Azure DevOps. Check VPN/network. Error: $($_.Exception.Message)"
        exit 1
    }
}

# --- Create work items ---
$created = @()
foreach ($story in $def.stories) {
    $parentId = if ($story.parentId) { $story.parentId } elseif ($def.parentId) { $def.parentId } else { $null }

    Write-Host "`n[$($story.title)]" -ForegroundColor Cyan
    $storyId = New-WorkItem "User Story" $story.title $story.description $story.acceptanceCriteria $parentId $story.storyPoints
    $created += @{ type="User Story"; id=$storyId; title=$story.title }

    if ($story.tasks) {
        foreach ($task in $story.tasks) {
            $taskParent = if ($WhatIf) { $null } else { $storyId }
            $taskId = New-WorkItem "Task" $task $null $null $taskParent $null
            $created += @{ type="Task"; id=$taskId; title=$task }
        }
    }
}

# --- Summary ---
$stories = ($created | Where-Object { $_.type -eq "User Story" }).Count
$tasks   = ($created | Where-Object { $_.type -eq "Task" }).Count
Write-Host "`nSummary: $stories User Stories + $tasks Tasks created." -ForegroundColor Cyan
if (-not $WhatIf -and $def.parentId) {
    Write-Host "Parent: $org/$projEnc/_workitems/edit/$($def.parentId)" -ForegroundColor DarkGray
}
