# Send to Munch — browser extension

🇫🇷 [En français plus bas](#-en-français)

Adds a **Send to Munch** button to MakerWorld model pages. One click, and the model is in the Munch-3MF tab of OrcaSlicer, already analyzed. With Munch-3MF 0.20 or later, it is also converted and opened in OrcaSlicer.

**[⬇ Download Send_to_Munch_0.4.2.zip](https://github.com/Dragg30000/munch-3mf/raw/main/browser-extension/Send_to_Munch_0.4.2.zip)**

You need **Munch-3MF 0.18.2 or later** in OrcaSlicer. Made for the **Snapmaker U1** on **Windows**, with Chrome, Brave, Edge or another Chromium browser.

## Install
1. Unzip the file somewhere it can stay: the browser reads the extension from that folder.
2. Open `chrome://extensions` (`brave://extensions`, `edge://extensions`) and turn on **Developer mode**.
3. Click **Load unpacked** and pick the `Send_to_Munch` folder.
4. Reload the MakerWorld page (F5).

To update: replace the files in the folder, click the round arrow on the extension, then reload the page.

## Use
1. On a model page, signed in to your MakerWorld account, pick **U1** in the printer menu. Your choice is remembered. With any other printer, the page stays MakerWorld's own.
2. Click **Send to Munch**, under the big green button.
   - OrcaSlicer is open: it takes the model, no new window. Several are open: the last one used takes it.
   - OrcaSlicer is closed: it starts after 3 or 4 seconds (accept if the browser asks).

Models end up in `Downloads/Munch`. The browser must save to the standard Downloads folder.

## Good to know
- It only acts when you click, one model at a time, with the file MakerWorld gives to your own account. It sends nothing anywhere else.
- Bambu Studio links are left alone.
- Permissions: MakerWorld pages (the button) and downloads (to save the 3MF in `Downloads/Munch/Envoi`).
- Unofficial, not affiliated with MakerWorld or Bambu Lab. MakerWorld can change its pages, or object to this kind of tool: use it at your own risk.
- Beta, without any warranty. GPL-3.0, like Munch-3MF.

## 🇫🇷 En français

Ajoute un bouton **Envoyer à Munch** aux pages de modèles de MakerWorld. Un clic, et le modèle est dans l'onglet Munch-3MF d'OrcaSlicer, déjà analysé. Avec Munch-3MF 0.20 ou plus récent, il est aussi converti et ouvert dans OrcaSlicer.

**[⬇ Télécharger Send_to_Munch_0.4.2.zip](https://github.com/Dragg30000/munch-3mf/raw/main/browser-extension/Send_to_Munch_0.4.2.zip)**

Il faut **Munch-3MF 0.18.2 ou plus récent** dans OrcaSlicer. Faite pour la **Snapmaker U1** sous **Windows**, avec Chrome, Brave, Edge ou un autre navigateur Chromium.

### Installer
1. Dézippe le fichier dans un endroit où il peut rester : le navigateur lit l'extension dans ce dossier.
2. Ouvre `chrome://extensions` (`brave://extensions`, `edge://extensions`) et active le **Mode développeur**.
3. Clique sur **Charger l'extension non empaquetée** et choisis le dossier `Send_to_Munch`.
4. Recharge la page MakerWorld (F5).

Pour mettre à jour : remplace les fichiers du dossier, clique sur la flèche ronde de l'extension, puis recharge la page.

### Utiliser
1. Sur la page d'un modèle, connecté à ton compte MakerWorld, choisis **U1** dans le menu des imprimantes. Le choix est retenu. Avec une autre imprimante, la page reste celle de MakerWorld.
2. Clique sur **Envoyer à Munch**, sous le gros bouton vert.
   - OrcaSlicer est ouvert : il prend le modèle, sans nouvelle fenêtre. Plusieurs sont ouverts : le dernier utilisé le prend.
   - OrcaSlicer est fermé : il démarre après 3 ou 4 secondes (accepte si le navigateur demande).

Les modèles sont rangés dans `Téléchargements/Munch`. Le navigateur doit enregistrer dans le dossier Téléchargements normal.

### Bon à savoir
- Elle n'agit que sur ton clic, un modèle à la fois, avec le fichier que MakerWorld donne à ton compte. Elle n'envoie rien ailleurs.
- Les liens de Bambu Studio ne sont pas touchés.
- Droits : les pages de MakerWorld (le bouton) et les téléchargements (pour poser le 3MF dans `Téléchargements/Munch/Envoi`).
- Non officielle, sans lien avec MakerWorld ni Bambu Lab. MakerWorld peut changer ses pages, ou refuser ce genre d'outil : à tes risques.
- Bêta, sans garantie. GPL-3.0, comme Munch-3MF.
