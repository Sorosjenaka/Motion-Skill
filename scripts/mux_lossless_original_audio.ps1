# Lossless Original Audio Muxer + Bit-Exact MD5 Verifier (Prevents HE-AACv2 SBR half-duration bugs)
param(
    [Parameter(Mandatory=$true)][string]$VideoOnlyMp4,
    [Parameter(Mandatory=$true)][string]$OriginalReferenceMp4,
    [Parameter(Mandatory=$true)][string]$OutputMp4
)

$ErrorActionPreference = "Stop"
ffmpeg -threads 4 -y -v error -i $VideoOnlyMp4 -i $OriginalReferenceMp4 -map 0:v:0 -map 1:a:0 -c:v copy -c:a copy -movflags +faststart $OutputMp4

$md5Orig = (ffmpeg -v error -i $OriginalReferenceMp4 -vn -c:a copy -f md5 -)
$md5Out  = (ffmpeg -v error -i $OutputMp4 -vn -c:a copy -f md5 -)
Write-Host "ORIG_AUDIO: $md5Orig"
Write-Host "OUT_AUDIO : $md5Out"
if ($md5Orig -ne $md5Out) {
    throw "Audio stream MD5 mismatch!"
}
Write-Host "VERIFIED: 100% bit-exact original audio preserved." -ForegroundColor Green
