$r='C:\Users\hun\Documents\mung_video'
$o=Join-Path $r 'glass_panel_challenge_v8'
$b='C:\Users\hun\Documents\BlenderPortable\blender-5.2.3-windows-x64\blender.exe'
& $b -b --threads 6 --python-exit-code 13 --python (Join-Path $r 'render_glass_v8.py') -- full *> (Join-Path $o 'render_full_resume.log')
$rc=$LASTEXITCODE
$rc | Set-Content (Join-Path $o 'render_full.exit')
if($rc -eq 0){ & python (Join-Path $r 'assemble_glass_v8.py') *> (Join-Path $o 'assemble.log'); $LASTEXITCODE | Set-Content (Join-Path $o 'assemble.exit') }
