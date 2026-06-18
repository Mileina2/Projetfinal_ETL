# Helper to start Docker Compose with Flink and submit the PyFlink job
# Usage: run from project root PowerShell

# 1. Download jars (if missing)
if (!(Test-Path "./flink-jars")) {
    Write-Host "Downloading Flink jars..."
    ./scripts/download_flink_jars.ps1
}

# 2. Start docker-compose
Write-Host "Starting Docker Compose services..."
Write-Host "Building Flink images..."
docker-compose build flink-jobmanager flink-taskmanager

Write-Host "Starting Docker Compose services..."
docker-compose up -d

Write-Host "Waiting for Flink JobManager to be ready (8081)..."
Start-Sleep -Seconds 8

# 3. Submit the Python Flink job from inside the JobManager container
Write-Host "Submitting Flink job..."
# Copy the Python file into container workspace is not necessary since workspace is mounted
docker exec -it flink_jobmanager /opt/flink/bin/flink run -py /workspace/kafka/flink_streaming.py

Write-Host "Flink job submitted. Check Flink web UI at http://localhost:8081"
