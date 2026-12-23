$r='C:\Users\hun\Documents\mung_video'
$o=Join-Path $r 'satisfying_series_samples'
$b='C:\Users\hun\Documents\BlenderPortable\blender-5.2.3-windows-x64\blender.exe'
& $b -b --threads 6 --python-exit-code 13 --python (Join-Path $r 'render_series_samples.py') -- full *> (Join-Path $o 'render_full.log')
$LASTEXITCODE | Set-Content (Join-Path $o 'render_full.exit')
