# Download required JARs for Flink (Kafka connector + PostgreSQL JDBC)
# Usage: run this script from project root in PowerShell

$dest = "./flink-jars"
if (!(Test-Path $dest)) { New-Item -ItemType Directory -Path $dest | Out-Null }

Write-Host "Downloading Flink Kafka connector and PostgreSQL JDBC to $dest"

$kafkaCandidates = @(
	"https://repo1.maven.org/maven2/org/apache/flink/flink-connector-kafka_2.12/1.16.0/flink-connector-kafka_2.12-1.16.0.jar",
	"https://repo1.maven.org/maven2/org/apache/flink/flink-sql-connector-kafka-0.10_2.12/1.16.0/flink-sql-connector-kafka-0.10_2.12-1.16.0.jar",
	"https://repo1.maven.org/maven2/org/apache/flink/flink-sql-connector-kafka_2.12/1.16.0/flink-sql-connector-kafka_2.12-1.16.0.jar"
)

$pgUrl = "https://repo1.maven.org/maven2/org/postgresql/postgresql/42.6.0/postgresql-42.6.0.jar"

$downloaded = @()

foreach ($url in $kafkaCandidates) {
	$fileName = Split-Path $url -Leaf
	$out = Join-Path $dest $fileName
	if (Test-Path $out) {
		Write-Host "$fileName already exists, skipping"
		$downloaded += $fileName
		break
	}

	try {
		Write-Host "Trying $url"
		Invoke-WebRequest -Uri $url -OutFile $out -UseBasicParsing -ErrorAction Stop
		Write-Host "Downloaded $fileName"
		$downloaded += $fileName
		break
	} catch {
		Write-Host "Could not download $url -- trying next candidate"
		Remove-Item -ErrorAction SilentlyContinue $out
	}
}

# Download PostgreSQL driver
$pgDest = Join-Path $dest (Split-Path $pgUrl -Leaf)
if (!(Test-Path $pgDest)) {
	try {
		Invoke-WebRequest -Uri $pgUrl -OutFile $pgDest -UseBasicParsing -ErrorAction Stop
		$downloaded += (Split-Path $pgUrl -Leaf)
	} catch {
		Write-Host "Warning: could not download PostgreSQL JDBC driver from $pgUrl. Please download it manually into $dest"
	}
} else {
	Write-Host "PostgreSQL JDBC already exists, skipping"
	$downloaded += (Split-Path $pgUrl -Leaf)
}

Write-Host "Downloaded (or already present):"; $downloaded | ForEach-Object { Write-Host " - $_" }
