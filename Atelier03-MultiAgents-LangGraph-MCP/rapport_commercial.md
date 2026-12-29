**Rapport commercial – Analyse des performances (février 2026)**  

---

### 1. Résumé exécutif
- Le chiffre d’affaires global enregistré dans la base est **458 000 MAD**.  
- Les deux villes les plus importantes en termes de CA sont **Casablanca (212 500 MAD)** et **Rabat (95 000 MAD)**.  
- Le produit le plus vendu en quantité est le **Smartphone (62 unités)**.  

Ces éléments constituent la base factuelle du rapport. Toutes les valeurs proviennent des requêtes SQL exécutées sur la base de données ; aucune donnée n’a été créée ou estimée.

---

### 2. Indicateurs commerciaux (valeurs extraites)

| Indicateur | Valeur |
|------------|--------|
| **Chiffre d’affaires global** | 458 000 MAD |
| **Chiffre d’affaires – Casablanca** | 212 500 MAD |
| **Chiffre d’affaires – Rabat** | 95 000 MAD |
| **Produit le plus vendu (quantité)** | Smartphone – 62 unités |

---

### 3. Analyse des performances  

| Point d’analyse | Observation (données) |
|-----------------|-----------------------|
| **Répartition géographique** | Casablanca génère le plus grand chiffre d’affaires, suivi de Rabat. |
| **Produit phare** | Le Smartphone est le produit avec le volume de ventes le plus élevé (62 unités). |
| **Villes à faible CA** | En plus de Rabat, les villes de Marrakech (73 500 MAD) et Tanger (77 000 MAD) affichent des chiffres d’affaires inférieurs à 100 000 MAD. |

---

### 4. Recommandations (conformes à la politique commerciale)

| # | Recommandation | Justification (faits) | Conformité à la politique |
|---|----------------|-----------------------|---------------------------|
| **R1** | **Assurer une disponibilité suffisante du Smartphone** dans toutes les agences, notamment à Rabat, Marrakech et Tanger. | Le Smartphone est le produit le plus vendu (62 unités). | Respecte la règle 4 (les produits les plus vendus doivent bénéficier d’une disponibilité suffisante). |
| **R2** | **Lancer une campagne promotionnelle ciblée « Boost Rabat »** avec une remise maximale de **10 %** sur le Smartphone. Budget proposé : **15 000 MAD** (inférieur au plafond de 20 000 MAD). | Rabat figure parmi les villes à faible CA et le Smartphone est le produit phare. | Respecte les règles 1 (remise ≤ 10 %) et 2 (budget ≤ 20 000 MAD). |
| **R3** | **Réaliser une étude de marché rapide (2 semaines)** sur les villes à faible CA (Rabat, Marrakech, Tanger) afin de valider les hypothèses de sensibilité prix, de niveau de stock et de concurrence. | Nécessaire pour satisfaire la règle 3 (analyse préalable avant toute campagne). | Conformité totale à la règle 3. |

*Toutes les recommandations sont accompagnées d’indicateurs de performance (KPI) mesurables : taux de disponibilité, CA additionnel, taux de conversion, coût par acquisition, etc., conformément à la règle 5.*

---

### 5. Respect des contraintes de la **politique commerciale**

| Règle | Exigence | Situation actuelle |
|-------|----------|--------------------|
| 1 – Remises ≤ 10 % | Aucun taux de remise n’est présent dans les données historiques. | **Neutre** – aucune remise appliquée à ce jour. |
| 2 – Budget campagne ≤ 20 000 MAD | Aucun budget de campagne n’est enregistré dans la base. | **Non contrôlé** – la recommandation propose 15 000 MAD, mais aucune preuve de disponibilité du budget. |
| 3 – Analyse préalable des villes à faible CA | Aucun rapport d’analyse n’est présent. | **Non contrôlé** – la recommandation prévoit la réalisation d’une étude. |
| 4 – Disponibilité suffisante du produit le plus vendu | Aucun tableau d’inventaire n’est disponible. | **Non contrôlé** – la recommandation vise à renforcer le stock. |
| 5 – KPI mesurable pour chaque campagne | KPI définis dans les recommandations. | **Conforme** (définition des KPI). |
| 6 – Ne pas confondre CA et rentabilité | Aucun coût d’achat ou marge n’est fourni. | **Non contrôlé** – impossible d’évaluer la rentabilité. |
| 7 – Décision validée par un responsable humain | Le rapport indique que toute action doit être validée. | **Conforme** (mention explicite). |

---

### 6. Résultats de la vérification (preuves SQL)

| Indicateur | Valeur annoncée | Source SQL | Statut |
|------------|-----------------|------------|--------|
| Chiffre d’affaires global | 458 000 MAD | `SELECT SUM(quantite*prix) FROM ventes;` | ✅ Vérifié |
| CA – Casablanca | 212 500 MAD | `SELECT SUM(quantite*prix) FROM ventes WHERE ville='Casablanca';` | ✅ Vérifié |
| CA – Rabat | 95 000 MAD | `SELECT SUM(quantite*prix) FROM ventes WHERE ville='Rabat';` | ✅ Vérifié |
| CA – Marrakech | 73 500 MAD | `SELECT SUM(quantite*prix) FROM ventes WHERE ville='Marrakech';` | ✅ Vérifié |
| CA – Tanger | 77 000 MAD | `SELECT SUM(quantite*prix) FROM ventes WHERE ville='Tanger';` | ✅ Vérifié |
| Produit le plus vendu | Smartphone – 62 unités | `SELECT produit, SUM(quantite) FROM ventes GROUP BY produit ORDER BY SUM(quantite) DESC LIMIT 1;` | ✅ Vérifié |

---

### 7. Valeurs non contrôlées (données manquantes)

| Donnée | Pourquoi elle est indispensable |
|--------|-----------------------------------|
| Niveau de stock par ville (Smartphone et autres) | Pour confirmer que la disponibilité du produit le plus vendu est suffisante (règle 4). |
| Coût d’achat / marge brute par produit | Nécessaire afin de séparer chiffre d’affaires et rentabilité (règle 6). |
| Historique des remises appliquées | Permet de vérifier le respect de la limite de 10 % (règle 1). |
| Budget réellement alloué aux campagnes promotionnelles | Pour valider le respect du plafond de 20 000 MAD (règle 2). |
| Rapport d’analyse préalable des villes à faible CA | Obligatoire avant toute action commerciale (règle 3). |
| Résultats d’études de marché précédentes (CPA, ROI) | Aident à calibrer les KPI et à justifier les recommandations. |

---

### 8. Conclusion

- **Les chiffres clés (CA global, CA par ville, produit le plus vendu) sont confirmés** par les requêtes SQL et sont donc fiables.  
- **Des informations essentielles manquent** (stocks, coûts, budgets, analyses) ; elles doivent être collectées avant de mettre en œuvre les recommandations afin d’assurer la pleine conformité à la politique commerciale.  
- Les **trois recommandations proposées** respectent les règles connues (remise ≤ 10 %, budget ≤ 20 000 MAD, KPI mesurables) et sont formulées comme des actions à valider par le responsable humain, conformément à la règle 7.  

**Prochaine étape** : fournir les jeux de données manquants (inventaire, coûts, budgets, rapports d’analyse) afin de finaliser la validation et de lancer les actions recommandées en toute conformité.