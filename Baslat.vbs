' Double-click to launch without a console window (pythonw).
Dim fso, dir, sh
Set fso = CreateObject("Scripting.FileSystemObject")
dir = fso.GetParentFolderName(WScript.ScriptFullName)
Set sh = CreateObject("WScript.Shell")
sh.Run "pythonw """ & dir & "\spider_pet.py""", 0, False
