# Quatre Vents

Rallye multijoueur dans le navigateur (téléphone et PC), en three.js. Aucune étape de construction : ce dossier est le site.

- `js/maps.js` : circuits, météos, heures, voitures (tous les réglages)
- `tex/` : textures calculées par `outils/tex.py` (aucune image empruntée)
- `js/world.js` : relief, route, décor, ciel, pluie et neige
- `js/car.js` : modèles, conduite, pilotes IA
- `js/net.js` : multijoueur (relais MQTT public, ou salon de page dans Claude)
- `js/input.js` : clavier, manette, doigts, inclinaison
- À chaque publication, monter la version du cache dans `sw.js`.

Bibliothèques : three.js et MQTT.js (licence MIT).
