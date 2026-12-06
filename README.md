# Lecteur Excel + Grafana Radar

La ligne 1 de la première feuille contient les noms des indicateurs ; la ligne 2 contient les valeurs numériques. Flask expose les données sur `http://127.0.0.1:5000/api/radar`.

## 1. Démarrer Flask

Windows CMD :
```bat
py -m venv .venv
.venv\\Scripts\\activate.bat
python -m pip install -r requirements.txt
python app.py
```
PowerShell :
```powershell
py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```
Ouvrir `http://127.0.0.1:5000`, importer le classeur, puis vérifier `http://127.0.0.1:5000/api/radar`.

## 2. Installer Grafana

Télécharger Grafana OSS pour Windows : https://grafana.com/grafana/download
Démarrer Grafana et ouvrir `http://localhost:3000`. Les identifiants initiaux sont généralement admin/admin.

## 3. Installer les plugins

Depuis un terminal administrateur, utiliser Grafana CLI (depuis le dossier `bin` de Grafana si nécessaire) :
```powershell
grafana cli plugins install yesoreyeram-infinity-datasource
grafana cli plugins install volkovlabs-echarts-panel
```
Redémarrer Grafana. Vérifier la compatibilité des versions : Business Charts 7.x requiert une version récente de Grafana ; la fiche de la version 7.3.0 indique Grafana >=12.3.
Docs : https://grafana.com/docs/plugins/yesoreyeram-infinity-datasource/latest/ et https://grafana.com/docs/plugins/volkovlabs-echarts-panel/latest/

## 4. Configurer Infinity

Dans Grafana : Connections > Data sources > Add data source > Infinity.
Dans un nouveau dashboard, ajouter un panel et configurer la requête Infinity :
- Type : JSON ; Source : URL
- URL : `http://127.0.0.1:5000/api/radar`
- Parser : Backend si l'option est disponible
- Format : Table ; Rows/Root selector : `data`
- Colonne `indicator` de type String ; colonne `value` de type Number.
Exécuter la requête et vérifier les deux champs.

## 5. Créer le radar Business Charts

Choisir la visualisation Business Charts, ouvrir Charts function / Code et coller :

```javascript
const frame = context.panel.data.series[0];
if (!frame) {
  return { title: { text: 'Aucune donnée', left: 'center', top: 'middle' } };
}
const indicatorField = frame.fields.find((f) => f.name === 'indicator');
const valueField = frame.fields.find((f) => f.name === 'value');
if (!indicatorField || !valueField) {
  return { title: { text: 'Champs indicator/value introuvables', left: 'center', top: 'middle' } };
}
const indicators = Array.from(indicatorField.values);
const values = Array.from(valueField.values).map(Number);
const maxValue = Math.max(1, ...values);
return {
  tooltip: {},
  radar: {
    indicator: indicators.map((name) => ({ name: String(name), max: maxValue * 1.15 })),
    radius: '65%'
  },
  series: [{
    name: 'Valeurs Excel',
    type: 'radar',
    data: [{ value: values, name: 'Ligne 2' }],
    areaStyle: { opacity: 0.18 }
  }]
};
```
Appliquer et sauvegarder le dashboard.

## 6. Utilisation

Démarrer Flask, importer le fichier Excel sur la page locale, puis actualiser le dashboard Grafana. Seul le dernier fichier importé est disponible ; les données sont en mémoire et disparaissent à l'arrêt du serveur Flask.

## Limites

- Première feuille uniquement ; lignes 1 et 2.
- Les valeurs de la ligne 2 doivent toutes être numériques et non vides.
- Au moins trois indicateurs sont requis.
- Les formules sont lues avec `data_only=True` : Excel doit avoir enregistré leur résultat.
- Flask écoute sur 127.0.0.1. Si Grafana tourne dans Docker, localhost désigne le conteneur ; une configuration réseau spécifique sera nécessaire.
