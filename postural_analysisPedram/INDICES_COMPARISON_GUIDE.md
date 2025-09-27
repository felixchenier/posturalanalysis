# Guide de Comparaison des Indices - Analyse Posturale

## 🎯 Objectif
Ce guide vous explique comment obtenir les **numéros d'index des données** pour chaque point clé sélectionné dans votre analyse posturale, afin de comparer vos résultats avec ceux de votre professeur.

## 🔍 Problème Résolu
Avant cette mise à jour, le système stockait seulement les **positions temporelles** (en secondes) des points clés, mais pas les **indices des données** (numéros de ligne). C'est probablement pourquoi vous obteniez des résultats différents de votre professeur.

## ✨ Nouvelles Fonctionnalités

### 1. **Stockage Automatique des Indices**
- Chaque fois que vous ajustez les sliders, le système calcule automatiquement les indices correspondants
- Les indices sont stockés en mémoire et disponibles pour les calculs

### 2. **Affichage des Indices**
- Dans le dashboard, vous verrez maintenant les indices à côté des positions temporelles
- Format: `Point: Temps = X.XXXs, Index = YYY`
- **Nouveau:** Affichage en temps réel des indices sous les sliders
- **Nouveau:** Les indices sont mis à jour automatiquement quand vous bougez les sliders

### 3. **Export des Indices**
- Bouton "📤 Exporter les indices pour comparaison" dans le dashboard
- Crée un fichier texte avec tous les indices et positions

### 4. **Script Utilitaire**
- `src/show_indices.py` : Affiche les indices actuels dans le terminal
- `test_indices.py` : Teste la fonctionnalité de conversion

## 🚀 Comment Utiliser

### Étape 1: Sélectionner les Points
1. Ouvrez votre dashboard (`python src/clean_dashboard.py`)
2. Chargez votre fichier Excel
3. Ajustez les sliders pour positionner les points clés
4. Les indices sont automatiquement calculés et stockés

### Étape 2: Voir les Indices
**Option A - Dashboard:**
- Les indices s'affichent automatiquement dans la section "Positions des points clés"
- **Nouveau:** Section "🔍 Indices en temps réel" qui se met à jour en direct
- **Nouveau:** Les indices sont visibles directement sur chaque slider
- Cliquez sur "📤 Exporter les indices pour comparaison" pour créer un fichier

**Option B - Terminal:**
```bash
cd src
python show_indices.py
```

### Étape 3: Comparer avec le Professeur
- Utilisez les indices exportés pour comparer avec les résultats de votre professeur
- Les indices correspondent aux numéros de ligne dans vos données Excel
- **Important:** Index 0 = première ligne de données (après l'en-tête)

## 📊 Exemple de Sortie

```
🔍 État actuel des points clés:
==================================================
📍 Points clés et leurs indices:
------------------------------
   Start           : Temps =    0.000s, Index = 0
   BS_Start        : Temps =    2.500s, Index = 25
   BS_Peak         : Temps =    3.200s, Index = 32
   Phase1_start    : Temps =    4.100s, Index = 41
   Phase1_End      : Temps =    6.800s, Index = 68
   Phase2_End      : Temps =    7.500s, Index = 75
   fin_BS_Peak     : Temps =    8.200s, Index = 82
   fin_leaning_End : Temps =    9.100s, Index = 91
   End             : Temps =    9.900s, Index = 99

📊 Phases calculées:
--------------------
   Quite_standing      :  2.500s
   BS                  :  0.700s
   Leaning             :  0.900s
   Phase1              :  2.700s
   Phase2              :  0.700s
   fin_BS              :  0.700s
   fin_leaning         :  0.900s
   fin_Quite_standing  :  0.800s
```

## 🔧 Fonctions Techniques Disponibles

### Dans le Code
```python
from main_dash import (
    get_current_positions_for_calculations,  # Positions temporelles
    get_current_indices_for_calculations,    # Indices des données
    get_current_phases_for_calculations,    # Phases calculées
    export_positions_and_indices_to_file    # Export vers fichier
)

# Obtenir les indices actuels
indices = get_current_indices_for_calculations()
print(f"BS_Start est à l'index: {indices['BS_Start']}")

# Exporter pour comparaison
export_positions_and_indices_to_file("comparaison_professeur.txt")
```

## 📁 Fichiers Créés

### Fichier d'Export
- **Nom:** `key_points_comparison_YYYYMMDD_HHMMSS.txt`
- **Contenu:** Toutes les positions, indices et phases
- **Format:** Texte lisible par l'humain
- **Usage:** Envoyer à votre professeur pour comparaison

## 🧪 Test de la Fonctionnalité

```bash
# Tester la conversion des positions vers indices
python test_indices.py

# Vérifier que le système fonctionne
cd src
python show_indices.py
```

## ⚠️ Points Importants

1. **Indices vs Lignes Excel:**
   - Index 0 = première ligne de données (ligne 2 dans Excel)
   - Index 1 = deuxième ligne de données (ligne 3 dans Excel)
   - etc.

2. **Précision:**
   - Les indices correspondent au point temporel le plus proche
   - Si vous sélectionnez 2.500s, l'index sera celui du point le plus proche de 2.500s

3. **Sauvegarde:**
   - Les indices sont sauvegardés automatiquement à chaque ajustement
   - Utilisez l'export pour conserver une copie permanente

## 🆘 Dépannage

### Problème: "Aucune position sauvegardée"
**Solution:** Ajustez d'abord les sliders dans le dashboard

### Problème: "Erreur d'import"
**Solution:** Assurez-vous que le dashboard a été exécuté au moins une fois

### Problème: Indices incorrects
**Solution:** Vérifiez que votre fichier Excel a une colonne "Time" valide

## 📞 Support

Si vous rencontrez des problèmes:
1. Vérifiez que tous les fichiers sont dans le bon répertoire
2. Exécutez `python test_indices.py` pour tester
3. Consultez les messages d'erreur dans le terminal

---

**🎯 Maintenant vous pouvez facilement comparer vos indices avec ceux de votre professeur!**
