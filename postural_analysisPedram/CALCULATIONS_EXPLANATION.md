# 📊 Explication des Calculs d'Analyse Posturale

## 🎯 Vue d'ensemble

Ce système d'analyse posturale calcule automatiquement les **durées des phases** et les **positions temporelles** des événements clés lors d'une tâche de maintien de l'équilibre. Les calculs sont basés sur l'identification de **9 points clés** dans le signal de Centre de Pression (CoP).

## 🔍 Points Clés Identifiés

Le système identifie automatiquement **9 points temporels** dans votre signal :

1. **Start** - Début de l'enregistrement
2. **BS_Start** - Début du balancement (Body Sway)
3. **BS_Peak** - Pic du balancement
4. **Phase1_start** - Début de la Phase 1
5. **Phase1_End** - Fin de la Phase 1
6. **Phase2_End** - Fin de la Phase 2
7. **fin_BS_Peak** - Pic final du balancement
8. **fin_leaning_End** - Fin de l'inclinaison finale
9. **End** - Fin de l'enregistrement

## 🧮 Calculs Automatiques

### 1. **Calcul des Durées des Phases**

Le système calcule automatiquement **8 phases** distinctes :

| Phase | Définition | Calcul |
|-------|------------|---------|
| **Quite_standing** | Position stable initiale | `BS_Start - Start` |
| **BS** | Balancement du corps | `BS_Peak - BS_Start` |
| **Leaning** | Inclinaison | `Phase1_start - BS_Peak` |
| **Phase1** | Première phase d'activité | `Phase1_End - Phase1_start` |
| **Phase2** | Deuxième phase d'activité | `Phase2_End - Phase1_End` |
| **fin_BS** | Balancement final | `fin_BS_Peak - Phase2_End` |
| **fin_leaning** | Inclinaison finale | `fin_leaning_End - fin_BS_Peak` |
| **fin_Quite_standing** | Retour à la stabilité | `End - fin_leaning_End` |

### 2. **Formule de Calcul**

Pour chaque phase, le système calcule :
```
Durée = Position_Fin - Position_Début
```

**Exemple concret :**
- Si `BS_Start = 2.5s` et `BS_Peak = 4.2s`
- Alors `Durée_BS = 4.2 - 2.5 = 1.7s`

### 3. **Durée Totale**

```
Durée_Totale = End - Start
```

## 📈 Où sont Utilisés ces Calculs

### **1. Interface Utilisateur (Dashboard)**

- **Affichage en temps réel** des positions des points clés
- **Calcul automatique** des durées des phases
- **Mise à jour dynamique** lors du déplacement des sliders

### **2. Stockage des Données**

- **Variable globale** `saved_positions` stocke toutes les positions
- **Accessible** pour d'autres calculs ou analyses
- **Pas de sauvegarde locale** (selon votre demande)

### **3. Fonctions d'Accès**

```python
# Obtenir les positions actuelles
positions = get_current_positions_for_calculations()

# Obtenir les phases calculées
phases = get_current_phases_for_calculations()

# Exemple d'utilisation
if 'Phase1' in phases:
    duree_phase1 = phases['Phase1']['duration']
    print(f"Phase 1 dure {duree_phase1} secondes")
```

## 🔧 Comment Ajuster les Calculs

### **1. Via les Sliders**
- Déplacez les **sliders en haut** pour ajuster les positions
- Les calculs se **mettent à jour automatiquement**
- Les nouvelles positions sont **sauvegardées en mémoire**

### **2. Précision des Mesures**
- **Pas de 0.01s** pour une précision milliseconde
- **Arrondi à 3 décimales** pour l'affichage
- **Calculs en temps réel** sans délai

## 📊 Exemple de Sortie

```
📊 Calculs des phases:

🎯 Quite_standing:
   Début: 0.000s
   Fin: 2.500s
   Durée: 2.500s

🎯 BS:
   Début: 2.500s
   Fin: 4.200s
   Durée: 1.700s

🎯 Leaning:
   Début: 4.200s
   Fin: 5.800s
   Durée: 1.600s

... (autres phases)

⏱ Durée totale: 15.300s
```

## 🎯 Applications Pratiques

### **1. Analyse Clinique**
- **Évaluation de l'équilibre** chez les patients
- **Comparaison** entre différentes conditions
- **Suivi longitudinal** des améliorations

### **2. Recherche**
- **Analyse statistique** des durées des phases
- **Corrélation** avec d'autres paramètres
- **Validation** de protocoles expérimentaux

### **3. Rééducation**
- **Objectifs de traitement** basés sur les durées
- **Mesure des progrès** au fil du temps
- **Personnalisation** des exercices

## ⚠️ Points Importants

1. **Les calculs sont automatiques** - pas besoin de formules manuelles
2. **Les positions sont sauvegardées en mémoire** - pas de fichiers locaux
3. **Mise à jour en temps réel** - chaque déplacement de slider recalcule tout
4. **Précision milliseconde** - adapté aux analyses cliniques
5. **9 points clés** - couvre tout le cycle postural

## 🔍 Dépannage

Si les calculs ne s'affichent pas :
1. **Vérifiez** que tous les sliders sont positionnés
2. **Assurez-vous** qu'un fichier Excel est chargé
3. **Regardez** la console pour les messages d'erreur
4. **Vérifiez** que les colonnes Time, COP AP, COP ML sont détectées

---

**💡 Conseil :** Les calculs se mettent à jour automatiquement à chaque ajustement des sliders. Utilisez cette fonctionnalité pour optimiser la précision de vos analyses posturales !




