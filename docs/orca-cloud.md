![The hungry U1 crunching a 3MF](visuals/orca_hero.gif){align=center}

**Eats any 3MF and spits out an OrcaSlicer project ready for your printer.** 🍽️ *(Formerly Mange-3MF.)*

Opened a MakerWorld or Printables model in Orca and got 4 × Generic ABS, the painting gone, or the author's printer and filaments instead of yours? The U1, our mascot, waits beside the plate: she asks for the 3MF and gives it back with every color, on your own settings, for your printer. No spool in the color the model wants? Mix it from the ones you have.

### 🌐 New: from MakerWorld in one click
Pick **U1** in MakerWorld's printer menu, click **Send to Munch**: the model lands in the Munch-3MF tab, already analyzed. Optional Chrome extension for the Snapmaker U1 on Windows.

**⬇ Download the extension:** https://github.com/Dragg30000/munch-3mf/raw/main/browser-extension/Send_to_Munch_0.4.1.zip

**Install it in Chrome (2 minutes):**
1. Unzip the file in a folder you'll keep.
2. Type `chrome://extensions` in Chrome's address bar, press Enter, and turn on **Developer mode** (top right).
3. Click **Load unpacked** (top left) and pick the `Send_to_Munch` folder.
4. Reload MakerWorld (F5), sign in, pick **U1**, click **Send to Munch**.

🇫🇷 Installation en français : https://github.com/Dragg30000/munch-3mf/blob/main/browser-extension/README.md

![From MakerWorld in one click](visuals/12_send_to_munch.jpg){align=center}

### ▶ Munch-3MF in 2 minutes

https://api.orcaslicer.com/api/v1/bundles/media/354a83f3-f914-46d5-a3a7-34df5739df69/content

![Before / after: a 7-color MakerWorld model, converted](visuals/01_cover.jpg){align=center}

### ✨ What you get
- 🖨️ **Every printer in Orca**: tool changers and IDEX (Snapmaker U1, Prusa XL, CORE One INDX, Flashforge Creator 5, Snapmaker J1, UltiMaker S5…), one nozzle with a color box (Bambu Lab AMS, Prusa MMU3, Flashforge AD5X IFS, Creality CFS, Anycubic ACE Pro, Qidi Box, Elegoo…), several nozzles (Bambu Lab H2D, H2C, X2D) or a single spool. Your settings are saved per printer: switch in one click.
- 🎨 **Exactly the model's colors**: one filament per color. 7 colors give 7 filaments, nothing split or merged unless you ask. Each color goes to the head or box slot whose spool looks most like it.
- 🌀 **Missing a color? Mix it**: click **Mix** next to a color and pick two or three of your filaments with their share, or a gradient from bottom to top, with the options of OrcaSlicer 2.5's mixed filaments. Suggested mixes come first and you see the result before you confirm. Orange from red + yellow: no extra spool, no extra slot.
- 🖌️ **Everything kept**: painting, per-part colors, modifiers, layer color changes and plates, and the editable text of OrcaSlicer projects.
- 🧱 **Rebuild a cut part** *(new in 0.17)*: pieces split across plates go back together, each keeping its color. Too big? **Scale to … %**.
- 🧩 **PrusaSlicer and Printables projects too**: parts, modifiers, painting, per-layer color changes and layer ranges come along. Plain 3MFs from CAD tools keep their colors.
- 🍽️ **Right there in Prepare**: open a 3MF that isn't set up for your printer and the U1 shows up beside the plate, offers to eat it, lets you pick colors and profiles and converts it on the spot.
- ⚙️ **Your settings**: printer, nozzles, process and plate, saved once from your Orca and shown like on the printer: one card per head, or your spools feeding your nozzle.
- ✏️ **Edit them right there**: in the Settings window, click **Edit** (or a head) to change each head's filament profile and spool color, its nozzle (Standard / High flow), the process and the plate.
- 🧮 **Purge like Orca**: on printers with a color box or several nozzles, the purge between colors is computed from the model's colors, the way Orca does it.
- 🧵 **Your filament presets, and Orca's**: each color gets the closest of your profiles (same material), or any of your presets or Orca's system presets for your printer, with **all** its settings. One profile can serve several colors, each keeping its own color.
- 👀 **See your colors before converting**: click a color swatch for **Orca's own color picker** *(basic colors, Orca palette, RAL, saved colors, shades of your color, Solid / Gradient)*, and the plate's thumbnail is repainted right away, shading kept. Click it to see it large and flip between **Model colors** and **Your colors**.
- 🪄 **With my spools**: more colors than heads? One click mixes the missing ones from your spools, redone when a color changes.
- ⏸️ **Pauses to change spools**: U1 without multiACE, colors changing by height? It pauses and says what to load.
- 🔢 **Your filament numbers**: click a color's number and pick another one, so each color lands on the slot you want (handy with a BMCU). Two colors swap; the painting follows.
- 🔗 **Merge colors**: two colors you'll print from the same spool? Click **Merge** next to a color and pick the other one, or **Merge them** when two colors have the same color and material. **Split** undoes it.
- ➕ **Extra colors**: add filaments the model doesn't use, with the color and profile you want.
- 1️⃣ **All in one color**: a single spool? One tick puts every part and the painting on your filament.
- 🧠 **Your choices remembered**: pick another profile for a color once, it comes back next time for the same color and material.
- 🛟 **The author's supports, your call**: one tick keeps the author's supports; otherwise your settings decide.
- 🎚️ **The author's quality, strength or speed**: one tick per tab of Orca's process keeps the author's layer height, walls and infill, or speeds. Speeds are never faster than your profile.
- 🌍 **23 languages, all of Orca's**: the tab and the panel follow Orca's language, or pick one in the tab. Translations by Claude: corrections are welcome on GitHub.
- 📥 **A drop folder** *(new in 0.18)*: save a 3MF in `Downloads/Munch/Envoi` (create the folder) and it's analyzed on its own.
- 😋 **A hungry U1**: drop a 3MF on the tab and she swallows it, chews, then burps the model's colors.

![Rebuild a cut part](visuals/11_rebuild.jpg){align=center}

![Missing a color? Mix it: orange from red + yellow](visuals/08_mix.jpg){align=center}

![With my spools](visuals/10_my_spools.jpg){align=center}

![Every printer in Orca](visuals/07_printers.jpg){align=center}

### 🚀 How it works
1. Save your usual settings once: **Settings › Save Orca's current settings**. Another printer? Save it too, then pick it next to **For**.
2. Open a 3MF in Orca and click **Eat it** when the U1 asks for it. Or drop it on the **Munch-3MF** tab (up to 500 MB), or pick one from your Downloads.
3. Check the colors (change one, add, merge or mix if you like), click **Convert**, then open the new project: copy its path, **Ctrl+O**, paste.

![She waits in Prepare](visuals/05_prepare.jpg){align=center}

![Your settings, one set per printer](visuals/03_settings.jpg){align=center}

![Ready to open](visuals/04_ready.jpg){align=center}

### 🌈 More colors than your printer holds?
The project always has one filament per color; the tab tells you when your printer holds fewer. Mix some of them from the spools you have: a mixed filament takes no slot. On the U1, above 4 filaments the G-code also uses T4, T5…: the **multiACE** virtual toolheads handle them. On a box printer, load more spools; on a single spool, tick **All in one color**. Or tick **One file per plate**.

### 📋 Requirements
OrcaSlicer 2.5 (2.5.1 or later for the panel in Prepare; checked with 2.5.3) and any filament printer Orca knows: 76 of them checked with their real Orca 2.5.3 profiles (Bambu Lab, Prusa, Flashforge, Creality, Qidi, Anycubic, Elegoo, Snapmaker, UltiMaker, Voron…). The plugin reads your 3MF and writes the converted project next to it, in your Downloads or in a folder you choose; it runs in the background. No network access, nothing collected.

### ☕ Support
Munch-3MF is free. If it saves you time, buy Dragg a coffee: https://ko-fi.com/dragg

### 📖 Full guide
Install, troubleshooting, what is kept: https://github.com/Dragg30000/munch-3mf/blob/main/GUIDE.md

### 🐞 Bugs & ideas
GitHub: https://github.com/Dragg30000/munch-3mf · issues: https://github.com/Dragg30000/munch-3mf/issues (English or French, with your printer)

### 🇫🇷 En français
L'onglet et le panneau parlent français quand Orca est en français, comme les 22 autres langues d'Orca. Pas la couleur du modèle ? Bouton « Mélange » : deux ou trois de vos filaments, en parts ou en dégradé. Mode d'emploi complet : https://github.com/Dragg30000/munch-3mf/blob/main/LISEZMOI.md

### ⚠️ Disclaimer / Avertissement
Beta, provided **as is, without any warranty** (GPL-3.0). **Use at your own risk**: always check the converted project before printing.
Bêta fournie **telle quelle, sans garantie**. **À vos risques et périls** : vérifiez toujours le projet converti avant d'imprimer.

🙏 Thanks to the **OrcaSlicer** team (the color picker is Orca's own, AGPL-3.0), to **Justin Hayes** for the FilamentMixer color model used by Orca's mixed filaments, and to **decay71** and the multiACE contributors.
— Dragg with his friend Claude
