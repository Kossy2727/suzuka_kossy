"""Run with the Windows Python installation which will run the management room."""
import base64
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]

if __name__ == "__main__":
    pythonw = Path(sys.executable).with_name("pythonw.exe")
    if os.name != "nt" or not pythonw.is_file():
        sys.exit("Windowsのインストール済みPythonで実行してください。")
    script = r"""
$ErrorActionPreference = 'Stop'
$desktop = [Environment]::GetFolderPath('DesktopDirectory')
$link = Join-Path $desktop '卒業記念サイト管理室.lnk'
$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($link)
$arguments = '"' + (Join-Path $env:ROOM_PROJECT 'tools\manager.py') + '" --open'
if ((Test-Path -LiteralPath $link) -and ($shortcut.TargetPath -ne $env:ROOM_PYTHON -or $shortcut.Arguments -ne $arguments)) {
    throw '同名の別のショートカットがあります。既存の項目を確認してください。'
}
$shortcut.TargetPath = $env:ROOM_PYTHON
$shortcut.Arguments = $arguments
$shortcut.WorkingDirectory = $env:ROOM_PROJECT
$shortcut.Description = '卒業記念サイトの下書き・同期・公開'
$shortcut.Save()
$test = $shell.CreateShortcut($link)
if ($test.TargetPath -ne $env:ROOM_PYTHON -or $test.Arguments -ne $arguments) { throw 'リンクの検証に失敗しました。' }
"""
    encoded = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
    shell = Path(os.environ["SystemRoot"])/"System32/WindowsPowerShell/v1.0/powershell.exe"
    subprocess.run([str(shell),"-NoProfile","-NonInteractive","-EncodedCommand",encoded],check=True,
                   env={**os.environ,"ROOM_PYTHON":str(pythonw),"ROOM_PROJECT":str(ROOT)})
    print("デスクトップの「卒業記念サイト管理室」を作成・確認しました。")
