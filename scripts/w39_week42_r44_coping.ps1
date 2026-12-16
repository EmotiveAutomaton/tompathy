# Read-only projection. A row token binds the added answer to the held redacted projection.
$ErrorActionPreference = "Stop"
$week = (Resolve-Path ".local/week-20261129").Path
$db = (Resolve-Path ".local/person-teacher/cb/isear.mdb").Path
$manifest = Get-Content "$week/week42/intake/isear-columns.json" -Raw | ConvertFrom-Json
if ((Get-FileHash -LiteralPath $db).Hash -ne $manifest.mdbSHA256) { throw 'Different release' }
$dest = Join-Path $week 'week42/intake/TP185-projection-keyed.tsv'
if (Test-Path -LiteralPath $dest) { throw 'Projection already present' }
$connection = [System.Data.Odbc.OdbcConnection]::new("Driver={Microsoft Access Driver (*.mdb, *.accdb)};Dbq=$db;ReadOnly=1;Exclusive=0;")
$lines = [Collections.Generic.List[string]]::new()
try {
    $connection.Open()
    $cmd = $connection.CreateCommand()
    $cmd.CommandText = 'SELECT [SUBJ],[EMOT],[SIT],[PLEA],[EXPC],[INTS],[CAUS],[COPING] FROM [DATA]'
    $reader = $cmd.ExecuteReader()
    while ($reader.Read()) {
        $parts = for ($i=0; $i -lt 7; $i++) { ([string]$reader.GetValue($i)).Trim().Replace("`r`n","`n").Replace("`r","`n") }
        $bytes = [Text.Encoding]::UTF8.GetBytes([string]::Join([char]31,[string[]]$parts))
        $token = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($bytes)).ToLowerInvariant()
        $answer = ([string]$reader.GetValue(7)).Trim()
        if ($answer -notmatch '^\d?$') {throw 'Unexpected answer type'}
        $lines.Add($token + [char]9 + $answer)
    }
    $reader.Close()
} finally { $connection.Dispose() }
if ($lines.Count -ne 7666) {throw 'Incomplete projection'}
[IO.File]::WriteAllLines($dest, $lines, [Text.UTF8Encoding]::new($false))
Get-FileHash -LiteralPath $dest | Select-Object -ExpandProperty Hash
