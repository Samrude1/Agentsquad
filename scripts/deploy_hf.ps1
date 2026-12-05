# Deploy backend/ folder to Hugging Face Space (samrude1/Agent-team).
# HF Space contains ONLY the contents of backend/ at its root, with its own history.
# This creates a commit on top of hf/main whose tree is main:backend and pushes it
# (fast-forward, no force, no binary files from the monorepo).
#
# Usage (repo root):  .\scripts\deploy_hf.ps1 "commit message"

param([string]$Message = "deploy: sync backend from main")

git fetch hf
if ($LASTEXITCODE -ne 0) { exit 1 }

$commit = git commit-tree "main:backend" -p hf/main -m $Message
if ($LASTEXITCODE -ne 0) { exit 1 }

git push hf "$($commit):refs/heads/main"
