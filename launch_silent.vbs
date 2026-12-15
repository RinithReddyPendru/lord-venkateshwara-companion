Set WshShell = CreateObject("WScript.Shell")
strPath = WshShell.CurrentDirectory
If Right(strPath, 1) <> "\" Then strPath = strPath & "\"

Dim pywPath
pywPath = "C:\Python314\pythonw.exe"
Set fso = CreateObject("Scripting.FileSystemObject")
If Not fso.FileExists(pywPath) Then
    pywPath = "pythonw.exe"
End If

WshShell.Run """" & pywPath & """ """ & strPath & "main.py""", 0, False
Set WshShell = Nothing
