KC DELI VIDEO DOWNLOADER 2.0.0

CRÉER L'INSTALLATEUR
1. Mettez TOUT le contenu de ce dossier à la racine de votre dépôt GitHub,
   y compris le dossier caché .github (GitHub Desktop le prend automatiquement).
2. Sur GitHub : Actions > Build Windows > Run workflow.
3. À la fin, téléchargez l'artifact KC_DELI_VideoDownloader_Setup (un .zip
   contenant le .exe).

INSTALLER
Lancez le .exe (Windows 10/11 64 bits). Aucun droit administrateur requis.
Désinstallation : Paramètres > Applications.

UTILISER
Collez un lien, « Analyser » pour voir les qualités, choisissez MP4 ou MP3,
puis « Télécharger ».

BON À SAVOIR
- Sans certificat de signature de code (payant), Windows SmartScreen affiche
  « Éditeur inconnu » au premier lancement : « Informations complémentaires »
  puis « Exécuter quand même ». Les propriétés du fichier et la liste des
  applications affichent bien KC DELI.
- YouTube change souvent : si les téléchargements échouent, relancez le
  workflow pour intégrer la dernière version de yt-dlp.
- L'historique reste dans %APPDATA%\KC DELI\Video Downloader.
- Ne téléchargez que des contenus que vous avez le droit de copier.
- Composants tiers : FFmpeg (GPL v3), yt-dlp, QuickJS-NG, pywebview.
  Inno Setup demande une licence pour un usage commercial (jrsoftware.org).
