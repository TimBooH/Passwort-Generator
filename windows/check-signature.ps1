# Verify both the application and setup before they enter the release pipeline.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Path,
    [Parameter(Mandatory)][string]$Version,
    [string]$SignedDirectory
)
$ErrorActionPreference = 'Stop'
$target = Get-Item -LiteralPath $Path
$enabled = $env:SIGNPATH_MODE -ceq 'required'
if ($env:SIGNPATH_MODE -and !$enabled) { throw 'Invalid SIGNPATH_MODE' }
if ($enabled -ne [bool]$SignedDirectory) { throw 'Inconsistent signing configuration' }

function Test-Product($File) {
    $info = $File.VersionInfo
    # Inno Setup pads the version resource strings with trailing spaces.
    if (([string]$info.ProductName).TrimEnd(' ') -cne 'PasswortGenerator' -or
        ([string]$info.ProductVersion).TrimEnd(' ') -notin @($Version, "$Version.0")) {
        throw "Unexpected metadata on $($File.Name): $($info.ProductName) $($info.ProductVersion)"
    }
}

Test-Product $target
if (!$enabled) {
    Write-Output "::notice::$($target.Name) has no configured Windows publisher. Sigstore remains separate."
    return
}

$items = @(Get-ChildItem -LiteralPath $SignedDirectory -Force)
if ($items.Count -ne 1 -or $items[0].PSIsContainer -or
    $items[0].Name -cne $target.Name -or ($items[0].Attributes -band [IO.FileAttributes]::ReparsePoint)) {
    throw 'Expected exactly the requested executable in the signed ZIP root.'
}
$candidate = $items[0]
Test-Product $candidate
$signature = Get-AuthenticodeSignature -LiteralPath $candidate.FullName
if ($signature.Status -ne 'Valid' -or $signature.SignatureType -ne 'Authenticode' -or
    !$signature.SignerCertificate -or !$signature.TimeStamperCertificate) {
    throw 'Missing or invalid timestamped Authenticode signature.'
}
$certHash = $signature.SignerCertificate.GetCertHashString([Security.Cryptography.HashAlgorithmName]::SHA256)
if ($certHash -ne $env:SIGNPATH_CERT_SHA256) { throw 'Unexpected signing certificate.' }
$verifiedHash = (Get-FileHash -LiteralPath $candidate.FullName -Algorithm SHA256).Hash
Copy-Item -LiteralPath $candidate.FullName -Destination $target.FullName -Force
if ((Get-FileHash -LiteralPath $target.FullName -Algorithm SHA256).Hash -ne $verifiedHash) {
    throw 'File changed during replacement.'
}
Write-Output "Authenticode verified for $($target.Name)."
