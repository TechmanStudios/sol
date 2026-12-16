<#
.SYNOPSIS
    Builds SOL Engine container images via Google Cloud Build and deploys the
    serverless + Spot Batch infrastructure via Terraform.

.DESCRIPTION
    1. Verifies sacred SOL Core SHA256 invariants (`sol_engine.py`, `default_graph.json`).
    2. Bootstraps Artifact Registry (`sol-engine`) so initial container pushes succeed.
    3. Submits multi-stage image builds (`sol-dashboard`, `sol-core-runner`, `sol-exciton-runner`)
       using `deploy/gcp/cloudbuild.yaml`.
    4. Runs Terraform (`deploy/gcp/terraform`) with Direct IAP or IAM Invoker Proxy fallback.

.EXAMPLE
    .\deploy\gcp\scripts\deploy_all.ps1 -ProjectId "my-gcp-project" -DryRun
    .\deploy\gcp\scripts\deploy_all.ps1 -ProjectId "my-gcp-project" -EnableDirectIap:$false -IapAllowedMembers @("user:founder@techmanstudios.com")
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$ProjectId,

    [string]$Region = "us-central1",

    [string]$VertexLocation = "global",

    [string]$ImageTag = "latest",

    [bool]$EnableDirectIap = $true,

    [string[]]$IapAllowedMembers = @(),

    [bool]$EnableSchedules = $true,

    [bool]$EnableCuratedGitPush = $true,

    [bool]$EnableGithubWif = $true,

    [string]$BillingAccountId = "",

    [switch]$SkipImageBuild,

    [switch]$PlanOnly,

    [switch]$DryRun
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..\..")).Path
$TerraformDir = Join-Path $RepoRoot "deploy\gcp\terraform"
$CloudBuildConfig = Join-Path $RepoRoot "deploy\gcp\cloudbuild.yaml"
$GcloudIgnoreFile = Join-Path $RepoRoot ".gcloudignore"
$VenvPython = Join-Path $RepoRoot ".venv\Scripts\python.exe"

Write-Host "=== SOL Engine Google Cloud Deployment ===" -ForegroundColor Cyan
Write-Host "Repo Root        : $RepoRoot"
Write-Host "GCP Project      : $ProjectId"
Write-Host "Region           : $Region (Vertex: $VertexLocation)"
Write-Host "Image Tag        : $ImageTag"
Write-Host "Access Mode      : $(if ($EnableDirectIap) { 'Direct Cloud Run IAP (--iap)' } else { 'IAM Invoker Fallback (gcloud run services proxy)' })"

# 1. Pre-flight Sacred Integrity Check
if (Test-Path $VenvPython) {
    Write-Host "`n[1/4] Verifying sacred SOL Core file digests..." -ForegroundColor Yellow
    & $VenvPython -m tools.cloud.job_entrypoint --verify-only
    if ($LASTEXITCODE -ne 0) {
        throw "Sacred file verification failed. Aborting deployment."
    }
}

# 2. Bootstrap APIs & Artifact Registry (prevents 'Image not found' on first Terraform apply)
Write-Host "`n[2/4] Ensuring Artifact Registry repository 'sol-engine' exists..." -ForegroundColor Yellow
$EnableApisCmd = @(
    "services", "enable",
    "artifactregistry.googleapis.com",
    "cloudbuild.googleapis.com",
    "--project=$ProjectId"
)
$CheckArCmd = @(
    "artifacts", "repositories", "describe", "sol-engine",
    "--location=$Region",
    "--project=$ProjectId",
    "--format=value(name)"
)
$CreateArCmd = @(
    "artifacts", "repositories", "create", "sol-engine",
    "--repository-format=docker",
    "--location=$Region",
    "--description=SOL Engine container images",
    "--project=$ProjectId"
)

if ($DryRun) {
    Write-Host "[DryRun] gcloud $($EnableApisCmd -join ' ')"
    Write-Host "[DryRun] gcloud $($CreateArCmd -join ' ') (if absent)"
} else {
    & gcloud @EnableApisCmd
    if ($LASTEXITCODE -ne 0) { throw "Failed enabling bootstrap GCP APIs." }

    $ErrorActionPreference = "Continue"
    $null = & gcloud @CheckArCmd 2>$null
    $ArExists = ($LASTEXITCODE -eq 0)
    $ErrorActionPreference = "Stop"

    if (-not $ArExists) {
        & gcloud @CreateArCmd
        if ($LASTEXITCODE -ne 0) { throw "Failed creating Artifact Registry repository 'sol-engine'." }
    }
}

# 3. Cloud Build Multi-Stage Image Build & Push
if (-not $SkipImageBuild) {
    Write-Host "`n[3/4] Building & pushing SOL container images via Cloud Build..." -ForegroundColor Yellow
    $BuildCmd = @(
        "builds", "submit",
        "--project=$ProjectId",
        "--config=$CloudBuildConfig",
        "--ignore-file=$GcloudIgnoreFile",
        "--substitutions=_REGION=$Region,_AR_REPO=sol-engine,_TAG=$ImageTag",
        $RepoRoot
    )
    if ($DryRun) {
        Write-Host "[DryRun] gcloud $($BuildCmd -join ' ')"
    } else {
        Push-Location $RepoRoot
        try {
            & gcloud @BuildCmd
            if ($LASTEXITCODE -ne 0) { throw "Cloud Build image build failed." }
        } finally {
            Pop-Location
        }
    }
} else {
    Write-Host "`n[3/4] Skipping image build (-SkipImageBuild)." -ForegroundColor DarkGray
}

# 4. Terraform Infrastructure Provisioning
Write-Host "`n[4/4] Provisioning GCP infrastructure via Terraform..." -ForegroundColor Yellow
$MembersJson = ConvertTo-Json -Compress -InputObject @($IapAllowedMembers)
$TfVars = @(
    "-var=project_id=$ProjectId",
    "-var=region=$Region",
    "-var=vertex_location=$VertexLocation",
    "-var=image_tag=$ImageTag",
    "-var=enable_direct_iap=$($EnableDirectIap.ToString().ToLower())",
    "-var=iap_allowed_members=$MembersJson",
    "-var=enable_schedules=$($EnableSchedules.ToString().ToLower())",
    "-var=enable_curated_git_push=$($EnableCuratedGitPush.ToString().ToLower())",
    "-var=enable_github_wif=$($EnableGithubWif.ToString().ToLower())",
    "-var=billing_account_id=$BillingAccountId"
)

$TerraformBin = Get-Command terraform -ErrorAction SilentlyContinue
if ($DryRun) {
    Write-Host "[DryRun] terraform -chdir=`"$TerraformDir`" init"
    Write-Host "[DryRun] terraform -chdir=`"$TerraformDir`" apply $($TfVars -join ' ')"
} elseif ($null -eq $TerraformBin) {
    throw "Terraform CLI ('terraform') was not found on PATH. Install Terraform >= 1.6 (e.g. 'winget install Hashicorp.Terraform') and re-run with -SkipImageBuild."
} else {
    & terraform "-chdir=$TerraformDir" init
    if ($LASTEXITCODE -ne 0) { throw "terraform init failed." }

    if ($PlanOnly) {
        & terraform "-chdir=$TerraformDir" plan @TfVars
        if ($LASTEXITCODE -ne 0) { throw "terraform plan failed." }
    } else {
        & terraform "-chdir=$TerraformDir" apply -auto-approve @TfVars
        if ($LASTEXITCODE -ne 0) { throw "terraform apply failed." }
    }
}

Write-Host "`n=== Deployment Summary ===" -ForegroundColor Green
if ($EnableDirectIap) {
    Write-Host "Dashboard Access (Direct IAP): Open the 'dashboard_url' Terraform output in your browser signed in as an allowed Techman Studios account."
} else {
    Write-Host "Dashboard Access (IAM Invoker Proxy): Run the local authenticated tunnel:"
    Write-Host "  gcloud run services proxy sol-dashboard --project=$ProjectId --region=$Region --port=8080" -ForegroundColor Cyan
}
Write-Host "Populate GitHub PAT for curated knowledge writebacks (once):"
Write-Host "  gcloud secrets versions add sol-github-pat --project=$ProjectId --data-file=<path-to-pat.txt>" -ForegroundColor Cyan
