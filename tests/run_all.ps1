# Startet alle Testszenen nacheinander headless und schreibt das Ergebnis nach check.log.
# Aufruf aus dem Projektordner:  powershell -ExecutionPolicy Bypass -File tests\run_all.ps1 -Godot "C:\Pfad\Godot_v4.8-stable_win64_console.exe"
# Alternativ den Pfad einmal in der Umgebungsvariable GODOT hinterlegen.
param(
	[string]$Godot = $env:GODOT,
	[int]$TimeoutSeconds = 120
)

$root = Split-Path -Parent $PSScriptRoot
$log = Join-Path $root "check.log"
$tests = @(
	"res://tests/combat/duel.tscn",
	"res://tests/combat/feedback.tscn",
	"res://tests/combat/lane.tscn",
	"res://tests/combat/gun.tscn",
	"res://tests/combat/door.tscn",
	"res://tests/combat/hits.tscn",
	"res://tests/combat/smooth.tscn",
	"res://tests/combat/forms.tscn",
	"res://tests/combat/combos.tscn",
	"res://tests/combat/waves.tscn",
	"res://tests/combat/warnings.tscn",
	"res://tests/combat/armor.tscn",
	"res://tests/generation/old_town.tscn",
	"res://tests/builds/builds.tscn",
	"res://tests/builds/calls.tscn",
	"res://tests/builds/finds.tscn",
	"res://tests/builds/powers.tscn",
	"res://tests/builds/chain.tscn",
	"res://tests/builds/augments.tscn",
	"res://tests/builds/trophies.tscn",
	"res://tests/meta/peal.tscn",
	"res://tests/meta/profile.tscn",
	"res://tests/meta/ledger.tscn",
	"res://tests/meta/dummy.tscn",
	"res://tests/meta/title.tscn",
	"res://tests/meta/pointer.tscn",
	"res://tests/meta/night.tscn",
	"res://tests/meta/balance.tscn",
	"res://tests/content/encounters.tscn",
	"res://tests/content/talks.tscn",
	"res://tests/content/meetings.tscn",
	"res://tests/content/market.tscn",
	"res://tests/content/reward.tscn",
	"res://tests/content/severin.tscn",
	"res://tests/content/catacombs.tscn",
	"res://tests/content/rooms.tscn",
	"res://tests/content/porch.tscn",
	"res://tests/content/sewers.tscn",
	"res://tests/audio/sound.tscn"
)

if (-not $Godot -or -not (Test-Path $Godot)) {
	Write-Host "Godot nicht gefunden. Pfad mit -Godot angeben oder die Umgebungsvariable GODOT setzen." -ForegroundColor Red
	exit 2
}

$lines = @("Testlauf $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')", "Godot: $Godot", "")
$failed = 0
$out = Join-Path $env:TEMP "godot_test_out.txt"
$err = Join-Path $env:TEMP "godot_test_err.txt"

foreach ($test in $tests) {
	$process = Start-Process -FilePath $Godot -ArgumentList @("--headless", "--path", "`"$root`"", $test) `
		-RedirectStandardOutput $out -RedirectStandardError $err -NoNewWindow -PassThru
	$finished = $process.WaitForExit($TimeoutSeconds * 1000)
	if (-not $finished) {
		$process.Kill()
		$process.WaitForExit()
	}
	$text = ((Get-Content $out -Raw -ErrorAction SilentlyContinue) + (Get-Content $err -Raw -ErrorAction SilentlyContinue))
	if (-not $text) { $text = "" }
	$pass = $finished -and ($text -match "(?m)^PASS:")
	if ($pass) {
		$summary = ($text -split "`r?`n" | Where-Object { $_ -match "^PASS:" } | Select-Object -First 1)
		$lines += "OK    $test   $summary"
		Write-Host "OK    $test" -ForegroundColor Green
	} else {
		$failed++
		$reason = if ($finished) { "kein PASS" } else { "Zeitlimit $TimeoutSeconds s" }
		$lines += "FAIL  $test   ($reason)"
		$lines += ($text.Trim() -split "`r?`n" | ForEach-Object { "      $_" })
		Write-Host "FAIL  $test   ($reason)" -ForegroundColor Red
	}
}

$lines += ""
$lines += "$($tests.Count - $failed) von $($tests.Count) Tests bestanden."
Set-Content -Path $log -Value $lines -Encoding UTF8
Write-Host "$($tests.Count - $failed) von $($tests.Count) Tests bestanden. Details in check.log"
exit $failed
