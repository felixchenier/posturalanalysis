# 📋 Condition Management Guide

## Overview

The Postural Analysis Dashboard includes a comprehensive condition management system that allows researchers to save, edit, and delete multiple experimental conditions for each participant. This guide provides detailed instructions for using these features effectively.

## 🎯 Key Features

### ✅ Data Validation System
- **Comprehensive Validation**: All required fields are validated before saving
- **Real-time Feedback**: Immediate error messages for missing or invalid data
- **Field Requirements**:
  - **Participant ID**: Must be non-empty string
  - **Foot Width**: Required numeric value for normalization
  - **Foot Length**: Required numeric value for normalization
  - **Eye Condition**: Must select "Ouverts" or "Fermés"
  - **Surface Condition**: Must select "Foam" or "Firm"

### ✏️ Edit Functionality
- **In-place Editing**: Modify existing conditions without losing data
- **Smart UI**: Edit button appears only when conditions exist
- **Seamless Workflow**: Auto-scroll to form for intuitive editing
- **Form Integration**: Edit confirmation button appears in participant form
- **Real-time Updates**: Changes reflected immediately in saved conditions list

### 🗑️ Delete Functionality
- **Safe Removal**: Delete unwanted conditions with confirmation
- **Data Integrity**: Removes from both UI and internal data structures
- **Immediate Updates**: Interface updates instantly after deletion

## 📖 Step-by-Step Usage

### Saving a New Condition

1. **Upload Data**: Load Excel file with postural data
2. **Fill Form**: Complete all required participant information:
   ```
   ✅ Participant ID: P001
   ✅ Foot Width: 9.5 cm
   ✅ Foot Length: 25.0 cm
   ✅ Eye Condition: Ouverts/Fermés
   ✅ Surface Condition: Foam/Firm
   ✅ Normalization: True/False
   ```
3. **Position Markers**: Set phase boundaries on the graph
4. **Calculate Features**: Click "🧮 Calculer les Caractéristiques"
5. **Save**: Click "💾 Sauvegarder les Calculs"

### Editing an Existing Condition

1. **Locate Condition**: Find the condition in "Conditions Sauvegardées" section
2. **Click Edit**: Press the "✏️" button next to the condition
3. **Auto-scroll**: Page automatically scrolls to participant form
4. **Form Population**: All fields are automatically filled with existing data
5. **Edit Button Appears**: "✏️ Confirmer les Modifications" button shows at bottom of form
6. **Make Changes**: Modify any fields as needed
7. **Confirm**: Click "✏️ Confirmer les Modifications" to save changes
8. **Success**: Condition is updated and edit mode is cleared

### Deleting a Condition

1. **Locate Condition**: Find the condition in "Conditions Sauvegardées" section
2. **Click Delete**: Press the "🗑️" button next to the condition
3. **Immediate Removal**: Condition is removed from both display and data
4. **No Confirmation**: Direct deletion for streamlined workflow

## 🔧 Technical Implementation

### Data Structure
```python
saved_condition = {
    'id': f"condition_{timestamp}",
    'participant_id': "P001",
    'foot_width': 9.5,
    'foot_length': 25.0,
    'eye_condition': "Ouverts",
    'surface_condition': "Foam",
    'normalize': True,
    'timestamp': "2024-01-15T10:30:00",
    'features': {...}  # Calculated features
}
```

### Validation Logic
```python
validation_errors = []
if not participant_id or participant_id.strip() == "":
    validation_errors.append("ID Participant")
if foot_width is None or foot_width <= 0:
    validation_errors.append("Largeur du Pied")
if foot_length is None or foot_length <= 0:
    validation_errors.append("Longueur du Pied")
if not eye_condition:
    validation_errors.append("Condition des Yeux")
if not surface_condition:
    validation_errors.append("Condition de Surface")
```

### UI State Management
- **Normal Mode**: Only "💾 Sauvegarder les Calculs" button visible
- **Edit Mode**: "✏️ Confirmer les Modifications" button appears in participant form
- **State Reset**: Edit mode cleared after successful save or cancel

## 🚨 Error Handling

### Validation Errors
```
❌ Erreur de Validation
Les champs suivants sont requis: ID Participant, Largeur du Pied
```
**Solution**: Fill in all required fields before saving

### Duplicate Conditions
```
⚠️ Attention
Condition déjà sauvegardée avec les mêmes paramètres
```
**Solution**: Modify parameters or use edit functionality to update existing condition

### Missing Features
```
❌ Aucune caractéristique à sauvegarder
```
**Solution**: Calculate features before attempting to save condition

## 🎨 User Experience Features

### Visual Feedback
- **Success Messages**: Green notifications for successful operations
- **Error Messages**: Red notifications for validation failures
- **Warning Messages**: Yellow notifications for duplicate conditions
- **Auto-clear**: Notifications disappear after 5 seconds

### Navigation
- **Auto-scroll**: Automatic scroll to relevant sections
- **Form Focus**: Edit mode highlights the participant form
- **Button States**: Dynamic button visibility based on application state

### Accessibility
- **Clear Labels**: Descriptive button text and icons
- **Color Coding**: Consistent color scheme for different actions
- **Responsive Design**: Works on all screen sizes

## 📊 Best Practices

### Data Organization
1. **Consistent Naming**: Use systematic participant IDs (P001, P002, etc.)
2. **Complete Information**: Fill all fields for better analysis
3. **Logical Grouping**: Group related conditions by participant
4. **Regular Cleanup**: Remove test or invalid conditions

### Workflow Efficiency
1. **Batch Processing**: Prepare all participant information in advance
2. **Template Usage**: Use consistent foot dimensions for same participants
3. **Validation First**: Ensure data quality before saving
4. **Regular Exports**: Export data regularly for backup

### Quality Assurance
1. **Double-check Data**: Verify participant information accuracy
2. **Consistent Conditions**: Use standard eye/surface condition labels
3. **Feature Validation**: Ensure features are calculated before saving
4. **Regular Backups**: Export Excel files for data preservation

## 🔍 Troubleshooting

### Common Issues

**Issue**: Edit button doesn't work
- **Cause**: No saved conditions exist
- **Solution**: Save at least one condition first

**Issue**: Form doesn't populate during edit
- **Cause**: Data corruption or invalid condition
- **Solution**: Delete and recreate the condition

**Issue**: Validation errors persist
- **Cause**: Hidden characters or invalid data types
- **Solution**: Clear fields and re-enter data manually

**Issue**: Delete button removes wrong condition
- **Cause**: UI state synchronization issue
- **Solution**: Refresh page and try again

### Debug Information
Enable debug mode in `config/settings.yaml`:
```yaml
dashboard:
  server:
    debug: true
```

Check browser console (F12) for detailed error messages.

## 📈 Advanced Usage

### Multi-Participant Studies
1. **Systematic IDs**: P001_Foam_Open, P001_Firm_Closed, etc.
2. **Batch Analysis**: Process all conditions for one participant before moving to next
3. **Comparison Studies**: Use consistent parameters across participants

### Longitudinal Studies
1. **Time-based IDs**: P001_Week1, P001_Week4, P001_Week8
2. **Progress Tracking**: Compare conditions over time
3. **Intervention Studies**: Before/after condition comparison

### Research Applications
1. **Protocol Standardization**: Use consistent condition parameters
2. **Data Quality**: Implement validation checks in research protocols
3. **Export Management**: Regular Excel exports for statistical analysis

---

*This guide covers all aspects of the condition management system. For additional technical details, see the main README.md and other documentation files.*
