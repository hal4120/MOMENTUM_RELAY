# Run from Project after a Release x64 build. Uses the real solver and player.
$ErrorActionPreference = 'Stop'
$csv = Join-Path $PSScriptRoot 'x64/HarbourRide.csv'
$start = [datetime]::UtcNow
$game = Start-Process -FilePath (Join-Path $PSScriptRoot 'x64/Release/Project.exe') -WorkingDirectory $PSScriptRoot -ArgumentList '--harbour-test' -PassThru -WindowStyle Hidden
if (!$game.WaitForExit(240000)) { throw 'Ride test timed out' }
if ($game.ExitCode -ne 0 -or (Get-Item $csv).LastWriteTimeUtc -lt $start) { throw 'Ride test failed to run' }
$rows = Import-Csv $csv
if ($rows.Count -ne 2560) { throw 'Incomplete ride log' }
function Test-RideSegment($first, $last, $axis, $seconds, [double]$travel) {
    $deck = $rows[$first].deck
    if ([int]$deck -lt 0) { throw "No deck at frame $first" }
    for ($i = $first; $i -le $last; $i++) {
        $row = $rows[$i]
        if ($row.frame -ne "$i" -or $row.deck -ne $deck) { throw "Lost deck at frame $i" }
        $offset = [double]$row.$axis - $travel * (1 - [math]::Cos(($i+1)*[math]::PI/30/$seconds))/2
        if ($i -eq $first) { $initial = $offset }
        if ([math]::Abs($offset - $initial) -gt 0.1) { throw "Ride drift at frame $i" }
    }
}
Test-RideSegment 6 479 y 8 382.5
Test-RideSegment 486 1629 x 19 (-4500)
Test-RideSegment 1716 2559 y 14 1701
if ($rows[1635].deck -ne '-1' -or [double]$rows[1635].y -lt 2200 -or
    [math]::Abs([double]$rows[1635].x - [double]$rows[1630].x) -gt 0.1) { throw 'Jump did not release rider' }
Write-Output 'Passed: freight lift, train, jump release and station lift.'
