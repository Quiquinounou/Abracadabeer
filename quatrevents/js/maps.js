// Les quatre circuits, les météos et les heures. Tout se règle ici.
export const MAPS = {
  neige: { nom: 'Col Blanc', sous: 'Neige et glace', half: 6.6, mu: 14.5, teinte: '#9fc3dc',
    pts: [[0,-320],[140,-330],[260,-270],[300,-140],[220,-40],[250,90],[360,180],[330,310],[190,340],[90,260],[-20,200],[-120,270],[-250,330],[-350,240],[-330,110],[-210,50],[-180,-60],[-290,-130],[-310,-260],[-170,-330]],
    amp: 34, amp2: 5, mont: 120, lac: [15, -70, 120], fog: '#c9d9e8', sable: '#ffffff', meteo: ['soleil', 'couvert', 'neige', 'blizzard', 'brouillard'], ciel: 0 },
  desert: { nom: 'Mer de Dunes', sous: 'Sable et mesas', half: 8, mu: 15.5, teinte: '#e0a35c',
    pts: [[0,-400],[220,-380],[380,-260],[400,-60],[270,60],[120,20],[40,120],[130,260],[320,300],[330,430],[120,450],[-90,380],[-160,230],[-310,180],[-420,40],[-380,-140],[-230,-170],[-190,-310]],
    amp: 26, amp2: 7, mont: 40, fog: '#e6cfae', sable: '#d9a066', meteo: ['soleil', 'couvert', 'sable', 'orage', 'brouillard'], ciel: 1 },
  ville: { nom: 'Grand Carrefour', sous: 'Asphalte et néons', half: 8, mu: 21, teinte: '#8f8bd8',
    coins: [[-240,-240],[120,-240],[120,-120],[360,-120],[360,120],[240,120],[240,360],[0,360],[0,120],[-120,120],[-120,240],[-360,240],[-360,0],[-240,0]], rayon: 30,
    amp: 0, amp2: 0, mont: 0, fog: '#b9c4d2', sable: '#8b8a88', meteo: ['soleil', 'couvert', 'pluie', 'orage', 'neige', 'brouillard'], ciel: 0 },
  foret: { nom: 'Bois Roux', sous: 'Terre et feuilles', half: 5.9, mu: 17, teinte: '#c8642c',
    pts: [[0,-260],[110,-300],[230,-250],[240,-130],[140,-60],[150,50],[270,110],[290,230],[180,300],[60,250],[0,150],[-90,110],[-130,200],[-230,270],[-330,200],[-310,70],[-200,10],[-190,-90],[-300,-160],[-270,-280],[-130,-300]],
    amp: 30, amp2: 4, mont: 45, lac: [-20, -80, 84], fog: '#c6d2d0', sable: '#8a6544', meteo: ['soleil', 'couvert', 'pluie', 'orage', 'neige', 'brouillard'], ciel: 0 },
};
// nuages, soleil (multiplicateur), brume, adhérence, pluie/neige/sable, sol mouillé, sol enneigé
export const METEO = {
  soleil:     { nom: 'Soleil', nuages: .34, sol: 1, brume: .0011, mu: 1 },
  couvert:    { nom: 'Couvert', nuages: .9, sol: .28, brume: .0019, mu: 1 },
  pluie:      { nom: 'Pluie', nuages: 1, sol: .16, brume: .0036, mu: .85, pluie: .6, eau: .85 },
  orage:      { nom: 'Orage', nuages: 1.1, sol: .08, brume: .0048, mu: .77, pluie: 1, eau: 1, eclairs: 1, noir: .45 },
  neige:      { nom: 'Neige', nuages: .95, sol: .3, brume: .0040, mu: .8, neige: .6, blanc: .9 },
  blizzard:   { nom: 'Blizzard', nuages: 1.1, sol: .14, brume: .0105, mu: .85, neige: 1, blanc: 1, vent: 1 },
  sable:      { nom: 'Tempête de sable', nuages: .8, sol: .35, brume: .0105, mu: .9, poussiere: 1, vent: 1 },
  brouillard: { nom: 'Brouillard', nuages: .85, sol: .25, brume: .0130, mu: .96 },
};
export const HEURES = {
  jour:  { nom: 'Jour', el: 34, az: 215, sun: '#fff0d8', si: 3.3, zen: '#2c69b4', hor: '#b7d3ea', hemi: 1.05, expo: 1, nuit: 0 },
  soir:  { nom: 'Crépuscule', el: 9, az: 196, sun: '#ffa865', si: 3.4, zen: '#4a6796', hor: '#edb793', hemi: .85, expo: 1.05, nuit: .35, fog: '#d3a894' },
  nuit:  { nom: 'Nuit', el: 32, az: 160, sun: '#9fbaff', si: .55, zen: '#060c1c', hor: '#16243f', hemi: .55, expo: 1.5, nuit: 1, fog: '#101a2e' },
};
export const VOITURES = {
  compacte: { nom: 'Compacte', sous: 'Vive en virage', acc: 1, vmax: 50, grip: 1.05 },
  coupe:    { nom: 'Coupé', sous: 'Rapide en ligne droite', acc: .97, vmax: 54, grip: .97 },
  pickup:   { nom: 'Pick-up', sous: 'À l’aise hors piste', acc: 1.03, vmax: 48.5, grip: .99, horsPiste: 1 },
};
export const COULEURS = ['#e8380d', '#1f5fd0', '#f2f2ee', '#f3b515', '#1d8a55', '#15171b', '#e0508f', '#5cc3dd'];
