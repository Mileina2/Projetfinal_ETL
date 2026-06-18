$urls = @(
 'https://repo1.maven.org/maven2/org/apache/flink/flink-connector-kafka_2.12/1.16.0/flink-connector-kafka_2.12-1.16.0.jar',
 'https://repo1.maven.org/maven2/org/apache/flink/flink-sql-connector-kafka_2.12/1.16.0/flink-sql-connector-kafka_2.12-1.16.0.jar'
)

New-Item -ItemType Directory -Force -Path .\flink-jars | Out-Null
$failed = @()
foreach ($u in $urls) {
  $name = Split-Path $u -Leaf
  $out = Join-Path .\flink-jars $name
  Write-Host "Trying $u"
  try {
    Invoke-WebRequest -Uri $u -OutFile $out -UseBasicParsing -ErrorAction Stop
    Write-Host "OK: $out"
  } catch {
    Write-Host "FAILED: $u -> $($_.Exception.Message)"
    $failed += $u
  }
}

if ($failed.Count -gt 0) {
  Write-Host "Fallback: download Flink binary and extract jars"
  $archive='flink-1.16.0-bin-scala_2.12.tgz'
  try {
    Invoke-WebRequest -Uri "https://archive.apache.org/dist/flink/flink-1.16.0/$archive" -OutFile $archive -UseBasicParsing -ErrorAction Stop
    Write-Host "Downloaded $archive"
    tar -xzf $archive
    $extracted = Get-ChildItem -Directory | Where-Object { $_.Name -like 'flink-1.16.0*' } | Select-Object -First 1
    if ($extracted) {
      Copy-Item -Path (Join-Path $extracted.FullName 'lib\*kafka*') -Destination .\flink-jars -Force -ErrorAction SilentlyContinue
      Copy-Item -Path (Join-Path $extracted.FullName 'lib\flink-connector-kafka*') -Destination .\flink-jars -Force -ErrorAction SilentlyContinue
      Get-ChildItem .\flink-jars | ForEach-Object { Write-Host "EXTRACTED: $($_.Name)" }
    } else {
      Write-Host "Could not find extracted flink dir"
    }
  } catch {
    Write-Host "Fallback failed: $($_.Exception.Message)"
    exit 1
  }
}

Write-Host "Done"