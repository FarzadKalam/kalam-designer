param([Parameter(Mandatory=$true)][string]$SpecPath)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName PresentationCore
$geometrySpec = [System.IO.File]::ReadAllText($SpecPath, [System.Text.Encoding]::UTF8) | ConvertFrom-Json
$finalGeometry = [System.Windows.Media.Geometry]::Empty
foreach ($part in $geometrySpec.parts) {
    $partGeometry = [System.Windows.Media.Geometry]::Parse($part.path).Clone()
    if ($part.cut) {
        $cutGeometry = [System.Windows.Media.Geometry]::Parse($part.cut)
        $partGeometry = [System.Windows.Media.Geometry]::Combine($partGeometry,$cutGeometry,[System.Windows.Media.GeometryCombineMode]::Exclude,$null)
    }
    if ($part.angle) { $partGeometry.Transform = [System.Windows.Media.RotateTransform]::new([double]$part.angle,128,128) }
    $finalGeometry = [System.Windows.Media.Geometry]::Combine($finalGeometry,$partGeometry,[System.Windows.Media.GeometryCombineMode]::Union,$null)
}
$geometryData = $finalGeometry.ToString([System.Globalization.CultureInfo]::InvariantCulture) -replace '^F[01]',''
$svgData = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" role="img"><title>Taze System / '+$geometrySpec.code+'</title><path fill="#211923" fill-rule="nonzero" d="'+$geometryData+'"/></svg>'
[System.IO.File]::WriteAllText($geometrySpec.output,$svgData,[System.Text.UTF8Encoding]::new($false))
Write-Output $geometrySpec.code
