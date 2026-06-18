; NSIS Installer Script for SIEM Dashboard
; Installation sous Windows avec configuration BD

!include "MUI2.nsh"
!include "x64.nsh"

; Nom et version
Name "SIEM Dashboard"
OutFile "dist\SIEM-Dashboard-installer.exe"
InstallDir "$PROGRAMFILES\SIEM-Dashboard"

; Interface
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_LANGUAGE "French"

; Section installation
Section "SIEM Dashboard"
    SetOutPath "$INSTDIR"
    
    ; Copier les fichiers
    File /r "dist\SIEM-Dashboard\*"
    
    ; Créer les raccourcis
    CreateDirectory "$SMPROGRAMS\SIEM-Dashboard"
    CreateShortCut "$SMPROGRAMS\SIEM-Dashboard\SIEM Dashboard.lnk" "$INSTDIR\SIEM-Dashboard.exe"
    CreateShortCut "$DESKTOP\SIEM Dashboard.lnk" "$INSTDIR\SIEM-Dashboard.exe"
    
    ; Créer l'entrée du panneau de contrôle pour la désinstallation
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\SIEM-Dashboard" ^
        "DisplayName" "SIEM Dashboard"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\SIEM-Dashboard" ^
        "UninstallString" "$INSTDIR\Uninstall.exe"
    
    ; Créer le script de désinstallation
    WriteUninstaller "$INSTDIR\Uninstall.exe"
SectionEnd

; Section désinstallation
Section "Uninstall"
    RMDir /r "$INSTDIR"
    RMDir /r "$SMPROGRAMS\SIEM-Dashboard"
    Delete "$DESKTOP\SIEM Dashboard.lnk"
    DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\SIEM-Dashboard"
SectionEnd
