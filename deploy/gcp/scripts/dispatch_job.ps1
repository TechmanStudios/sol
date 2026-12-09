<#
.SYNOPSIS
    Enqueues or executes an on-demand SOL Engine or Exciton-MoA workload on Google Cloud.

.DESCRIPTION
    Supports routing via Cloud Tasks FIFO domain queues (`-Mode tasks`, default)
    or direct Cloud Workflows execution (`-Mode workflows`). Automatically selects
    Cloud Run Jobs (<4h) or GCE Spot Batch VMs (>=4h or `-Tier spot_batch`).

.EXAMPLE
    .\deploy\gcp\scripts\dispatch_job.ps1 -ProjectId "my-gcp-project" -Suite pipeline -ExtraArgs @("--cycles", "3") -DryRun
    .\deploy\gcp\scripts\dispatch_job.ps1 -ProjectId "my-gcp-project" -Suite self-train -Tier spot_batch -BudgetHours 8 -ExtraArgs @("--self-train-mode", "overnight", "--generations", "20", "--budget-hours", "8.0")
    .\deploy\gcp\scripts\dispatch_job.ps1 -ProjectId "my-gcp-project" -Suite sweep-shard -Tier spot_batch -Tasks 8 -Parallelism 8 -BudgetHours 4
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$ProjectId,

    [string]$Region = "us-central1",

    [ValidateSet(
        "pipeline",
        "hippocampus",
        "cortex",
        "self-train",
        "sovereign-burnin",
        "sweep-shard",
        "rsi",
        "exciton",
        "exciton-pulse",
        "exciton-daily",
        "exciton-drift",
        "exciton-consumers",
        "exciton-governance",
        "exciton-promotion",
        "exciton-lessons",
        "exciton-advisory",
        "exciton-decision-report",
        "exciton-decision-monitor",
        "exciton-repro"
    )]
    [string]$Suite = "pipeline",

    [ValidateSet("auto", "cloud_run_job", "spot_batch")]
    [string]$Tier = "auto",

    [ValidateRange(0.1, 168.0)]
    [double]$BudgetHours = 1.0,

    [ValidateRange(1, 100)]
    [int]$Tasks = 1,

    [int]$Parallelism = 0,

    [string]$SpotMachineType = "n2d-highcpu-4",

    [switch]$EnableLocalSsd,

    [string]$RunId = "",

    [string[]]$ExtraArgs = @(),

    [ValidateSet("tasks", "workflows")]
    [string]$Mode = "tasks",

    [string]$SchedulerServiceAccount = "",

    [switch]$Wait,

    [switch]$DryRun
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$EffectiveRunId = if ([string]::IsNullOrWhiteSpace($RunId)) {
    "$Suite-$([DateTimeOffset]::UtcNow.ToUnixTimeSeconds())"
} else {
    $RunId
}
$EffectiveParallelism = if ($Parallelism -gt 0) { $Parallelism } else { $Tasks }
$EffectiveSchedulerSa = if ([string]::IsNullOrWhiteSpace($SchedulerServiceAccount)) {
    "sol-scheduler-sa@$ProjectId.iam.gserviceaccount.com"
} else {
    $SchedulerServiceAccount
}

$QueueName = if ($Suite -match "^exciton") {
    "sol-exciton-snowball-q"
} elseif ($Suite -eq "rsi") {
    "sol-rsi-q"
} else {
    "sol-core-q"
}

$WorkflowInput = [ordered]@{
    suite             = $Suite
    run_id            = $EffectiveRunId
    tier              = $Tier
    budget_hours      = $BudgetHours
    tasks             = $Tasks
    parallelism       = $EffectiveParallelism
    spot_machine_type = $SpotMachineType
    enable_local_ssd  = [bool]$EnableLocalSsd
    extra_args        = @($ExtraArgs)
}
$WorkflowInputJson = ConvertTo-Json -Compress -Depth 6 -InputObject $WorkflowInput

Write-Host "=== SOL Cloud Workload Dispatch ===" -ForegroundColor Cyan
Write-Host "Project / Region : $ProjectId / $Region"
Write-Host "Suite / Run ID   : $Suite / $EffectiveRunId"
Write-Host "Compute Tier     : $Tier (Budget: ${BudgetHours}h, Tasks: $Tasks)"
Write-Host "Dispatch Mode    : $Mode $(if ($Mode -eq 'tasks') { "($QueueName)" } else { '(sol-dispatcher)' })"
Write-Host "Workflow Input   : $WorkflowInputJson"

if ($Mode -eq "workflows") {
    $WfAction = if ($Wait) { "run" } else { "execute" }
    $WfCmd = @(
        "workflows", $WfAction, "sol-dispatcher",
        "--project=$ProjectId",
        "--location=$Region",
        "--data=$WorkflowInputJson"
    )
    if ($DryRun) {
        Write-Host "[DryRun] gcloud $($WfCmd -join ' ')"
        return
    }
    & gcloud @WfCmd
    if ($LASTEXITCODE -ne 0) { throw "Failed dispatching sol-dispatcher via Cloud Workflows." }
    return
}

# Mode == "tasks": enqueue OAuth-authenticated HTTP task targeting Cloud Workflows REST API
$WorkflowExecUrl = "https://workflowexecutions.googleapis.com/v1/projects/$ProjectId/locations/$Region/workflows/sol-dispatcher/executions"
$TaskBodyJson = ConvertTo-Json -Compress -Depth 6 -InputObject ([ordered]@{
    argument = $WorkflowInputJson
})

$TempBodyFile = Join-Path ([System.IO.Path]::GetTempPath()) "sol-task-$EffectiveRunId.json"
try {
    $Utf8NoBom = New-Object System.Text.UTF8Encoding($false)
    [System.IO.File]::WriteAllText($TempBodyFile, $TaskBodyJson, $Utf8NoBom)

    $TaskCmd = @(
        "tasks", "create-http-task",
        "--project=$ProjectId",
        "--location=$Region",
        "--queue=$QueueName",
        "--url=$WorkflowExecUrl",
        "--method=POST",
        "--header=Content-Type: application/json",
        "--body-file=$TempBodyFile",
        "--oauth-service-account-email=$EffectiveSchedulerSa",
        "--oauth-token-scope=https://www.googleapis.com/auth/cloud-platform"
    )

    if ($DryRun) {
        Write-Host "[DryRun] Task Body JSON: $TaskBodyJson"
        Write-Host "[DryRun] gcloud $($TaskCmd -join ' ')"
        return
    }

    & gcloud @TaskCmd
    if ($LASTEXITCODE -ne 0) { throw "Failed enqueueing task into Cloud Tasks queue '$QueueName'." }
    Write-Host "Enqueued '$EffectiveRunId' into FIFO queue '$QueueName'." -ForegroundColor Green
} finally {
    if (Test-Path $TempBodyFile) {
        Remove-Item -Path $TempBodyFile -Force -ErrorAction SilentlyContinue
    }
}
