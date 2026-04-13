# Azure DevOps Work Item Automation

Create user stories and tasks in Azure DevOps from JSON definition files. Uses Windows/NTLM auth — no PATs or tokens needed.

## Quick Start

```powershell
# Preview (dry run)
.\scripts\ado-create-workitems.ps1 -DefinitionFile .\scripts\ado-definitions\example-us03.json -WhatIf

# Create work items
.\scripts\ado-create-workitems.ps1 -DefinitionFile .\scripts\ado-definitions\example-us03.json
```

## Create Your Own

1. Copy the template:
   ```powershell
   Copy-Item .\scripts\ado-definitions\_template.json .\scripts\ado-definitions\my-feature.json
   ```
2. Edit the JSON — set `parentId`, fill in stories, acceptance criteria, and tasks.
3. Preview with `-WhatIf`, then run without it to create.

## JSON Format

```json
{
  "parentId": 344940,
  "stories": [
    {
      "title": "My User Story Title",
      "storyPoints": 5,
      "description": "As a <role>, I want <goal> so that <benefit>.",
      "acceptanceCriteria": "<ul><li>Criterion 1</li><li>Criterion 2</li></ul>",
      "tasks": [
        "Task 1 description",
        "Task 2 description"
      ]
    }
  ]
}
```

Optional top-level fields: `org`, `project`, `area`, `iteration` (defaults to EDAV/Platform Team/Integration Team).

## Files

| File | Purpose |
|------|---------|
| `scripts/ado-create-workitems.ps1` | Reusable script |
| `scripts/ado-definitions/_template.json` | Blank template |
| `scripts/ado-definitions/example-us03.json` | Working example |

## Requirements

- Windows domain credentials (CDC network)
- PowerShell 5.1+
- Network access to `devops.cdc.gov`
