
 JellyU - User und Rechtemanager für Jellyfin \
 der einfache Weg große Usermengen in Jellyfin zu verwalten
========================================================================



1\. BENÖTIGTE DATEIEN IM PROJEKTORDNER

\------------------------------------------------------------------------

Lege auf dem Desktop folgenden Ordner an:

- Jellyu



Lade das Projekt herunter und kopiere diese beiden Dateien hinein:

- jellyu.py   (Python-Quellcode)

- jellyu.ico  (Icon - Bitte nicht ändern, würde mich freuen)





2\. PYTHON AUF EINEM NEUEN PC INSTALLIEREN

\------------------------------------------------------------------------

Falls Python noch nicht installiert ist:

1. Aktuellen Windows Installer (64-bit) unter https://www.python.org

    herunterladen.

2. WICHTIG: Auf der ersten Installationsseite unbedingt den Haken bei

   "Add python.exe to PATH" setzen!





3\. EINMALIGE VORBEREITUNG (BIBLIOTHEKEN INSTALLIEREN)

\------------------------------------------------------------------------

 1. Öffne den Ordner C:\Users\<deinbenutzer>\Desktop\Jellyu im Explorer.

 2. Klicke oben in die Adresszeile, tippe "cmd" ein und drücke Enter.

 3. Installiere die benötigten Pakete requests & pyinstaller folgendermaßen:



    py -m pip install requests pyinstaller





4\. FERTIGE WINDOWS-EXE BAUEN

\------------------------------------------------------------------------

Führe in der geöffneten CMD-Konsole im Ordner "Jellyu" folgenden Befehl danach aus:



 py -m PyInstaller --onefile --windowed --clean --icon=jellyu.ico --add-data "jellyu.ico;." jellyu.py



Ergebnis:

 - Die fertige exe liegt nach Abschluss dann im Unterordner "dist".

 - Danach kannst du die das Programm auf jedem x64 Windows Rechner verwenden.

   den Rest kannst du nach bedarf Löschen





5\. KURZANLEITUNG ZUR PROGRAMMBEDIENUNG

\------------------------------------------------------------------------

 - (Start \& Einstellungen):

   Jellyfin-URL, API-Key, Rechte-Profil Kinder/Erwachsene, mit Standardpasswort

   und gewünschter Aktion Hinzufügen/Aktualisieren, Löschkontrolle, Löschen wählen.



 - (Benutzer - CSV / Manuell):

   - CSV-Modus: Zelle A1 muss "username" enthalten, darunter folgen die

     Benutzernamen. Beim Löschen werden alle NICHT in der CSV gelisteten

     Konten entfernt das Konto Admin bleibt immer unberührt. Beim Hinzufügen

     werden die Konten Batch nach Vorgabe angelegt. (bisher max. 500 getestet)

   - Manueller Modus: Benutzernamen direkt eintippen (pro Zeile ein Name

     oder mit Komma bzw. Semikolon getrennt). Beim Löschen werden gezielt nur

     die eingetragenen Nutzer entfernt. Oder es werden speziell nur die Rechte

     für diese Nutzer angepasst.



 - (Bibliotheks-Zugriffe):

   Bibliotheken vom Server abrufen und für die gewählte

   Nutzergruppe je nach Auswahl freigeben (Standard: 0 Freigaben).

========================================================================



========================================================================

   FÜR APPLE USER
========================================================================


1\. BENÖTIGTE DATEIEN IM PROJEKTORDNER

\------------------------------------------------------------------------

Lege auf deinem Schreibtisch folgenden Ordner an:

 Jellyu



Lade das Projekt herunter und kopiere alle Dateien hinein:

 - jellyu.py           (Hauptprogramm / Python-Quellcode)

 - jellyu.ico          (Fenster-Icon für das Programm)

 - jellyu.icns         (macOS-App-Icon für Finder \& Dock)





2\. PYTHON AUF EINEM NEUEN MAC INSTALLIEREN

\------------------------------------------------------------------------

Falls Python 3 noch nicht installiert ist (oder das vorinstallierte macOS-

Python eine veraltete Tkinter-Version meldet):

 1. Offiziellen macOS-Installer von https://www.python.org/downloads/

    herunterladen und ausführen (bringt aktuelles Python 3 \& Tcl/Tk mit).

 2. Nach der Installation im Ordner "Programme/Python 3.x" optional die

    Datei "Install Certificates.command" per Doppelklick ausführen.





3\. TERMINAL ÖFFNEN \& BIBLIOTHEKEN INSTALLIEREN

\------------------------------------------------------------------------

 1. Öffne die App "Terminal" (über Spotlight: Cmd + Leertaste -> "Terminal").

 2. Wechsle in deinen Projektordner:


   cd \~/Desktop/Jellyu

 3. Installiere die benötigten Pakete (requests & pyinstaller):


    python3 -m pip install requests pyinstaller


4\. FERTIGE macOS-APP (.app) BAUEN

\------------------------------------------------------------------------

Führe im Terminal im Ordner "Jellyu" folgenden Befehl aus

(Wichtig: Unter macOS wird bei --add-data ein Doppelpunkt ":" genutzt):
(Für MacOS mit Apple Silicon wird noch ein Comandline tool benötigt,
einfach das erste build ausführen und fehlschlagen lassen, danach wird die Installation angeboten.
oder vorab noch xcode-select --install ausführen.

 -- Mit .icns-Datei (empfohlen für echtes Mac-Dock-Icon):

 python3 -m PyInstaller --windowed --clean --icon=jellyu.icns --add-data "jellyu.ico:." jellyu.py



Hinweis zu --onefile auf dem Mac:

 Bei grafischen Apps (--windowed) erzeugt PyInstaller unter macOS automatisch

 ein sauberes Programmpaket "jellyu.app" im Ordner "dist". Das

 Flag "--onefile" sollte unter macOS bei GUI-Apps weggelassen werden.



5\. FERTIGE APP STARTEN \& GATEKEEPER-HINWEIS

\------------------------------------------------------------------------

 - Deine fertige App liegt unter: \~/Desktop/Jellyu/dist/jellyu.app

 - Du kannst sie einfach in deinen Programme-Ordner ("Applications") ziehen.

 - Falls macOS beim ersten Start meldet, dass die App von einem

   "nicht verifizierten Entwickler" stammt:

   Rechtsklick (oder Ctrl + Klick) auf "jellyu.app" -> "Öffnen"

   -> im Dialog erneut auf "Öffnen" klicken (danach startet sie immer normal).

========================================================================



