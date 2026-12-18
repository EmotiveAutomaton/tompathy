# Read-only projection. A row token binds the added answer to the held redacted projection.
$ErrorActionPreference = "Stop"
$week = (Resolve-Path ".local/week-20261129").Path
$db = (Resolve-Path ".local/person-teacher/cb/isear.mdb").Path
$manifest = Get-Content "$week/week42/intake/isear-columns.json" -Raw | ConvertFrom-Json
if ((Get-FileHash -LiteralPath $db).Hash -ne $manifest.mdbSHA256) { throw 'Different release' }
$dest = Join-Path $week 'week42/intake/TP212-projection.tsv'
if (Test-Path -LiteralPath $dest) { throw 'Projection already present' }
$connection = [System.Data.Odbc.OdbcConnection]::new("Driver={Microsoft Access Driver (*.mdb, *.accdb)};Dbq=$db;ReadOnly=1;Exclusive=0;")
$lines = [Collections.Generic.List[string]]::new()
try {
    $connection.Open()
    $cmd = $connection.CreateCommand()
    $cmd.CommandText = 'SELECT * FROM [DATA] WHERE 1=0'
    $schema=$cmd.ExecuteReader([System.Data.CommandBehavior]::SchemaOnly)
    $names=@($schema.GetSchemaTable() | Select-Object -ExpandProperty ColumnName)
    $schema.Close()
    $lines.Add(($names -join [char]9))
    $cmd.CommandText = 'SELECT [SUBJ],[EMOT],[SIT],[PLEA],[EXPC],[INTS],[CAUS],[COPING],[WHEN],[LONG],[ERGO],[TROPHO],[TEMPER],[EXPRES],[MOVE],[EXP1],[EXP2],[EXP10],[PARAL],[CON],[PLAN],[FAIR],[MORL],[SELF],[RELA],[VERBAL],[NEUTRO] FROM [DATA]'
    $reader = $cmd.ExecuteReader()
    while ($reader.Read()) {
        $parts = for ($i=0; $i -lt 7; $i++) { ([string]$reader.GetValue($i)).Trim().Replace("`r`n","`n").Replace("`r","`n") }
        $bytes = [Text.Encoding]::UTF8.GetBytes([string]::Join([char]31,[string[]]$parts))
        $token = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($bytes)).ToLowerInvariant()
        $answer = for ($j=7; $j -lt $reader.FieldCount; $j++) {
            $val=([string]$reader.GetValue($j)).Trim()
            if ($val -notmatch '^-?\d*$') { throw 'Non-numeric code' }
            $val
        }
        $lines.Add($token + [char]9 + ($answer -join [char]9))
    }
    $reader.Close()
} finally { $connection.Dispose() }
if ($lines.Count -ne 7667) {throw 'Incomplete projection'}
[IO.File]::WriteAllLines($dest, $lines, [Text.UTF8Encoding]::new($false))
Get-FileHash -LiteralPath $dest | Select-Object -ExpandProperty Hash
