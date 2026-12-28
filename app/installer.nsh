; Whoever takes the program off the computer also loses the pepi-drive:// links it had signed up for (main.js). Not when it only makes room for a newer one.
!macro customUnInstall
  ${ifNot} ${isUpdated}
    DeleteRegKey HKCU "Software\Classes\pepi-drive"
  ${endIf}
!macroend
