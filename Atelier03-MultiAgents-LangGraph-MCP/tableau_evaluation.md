### Tableau d'évaluation complété

| Scénario | Agents exécutés | Outils MCP | Résultat valide ? |
|---|---|---|---|
| CA global | data_agent, quality_agent | execute_sql (détail non relevé) | **Oui** : 458 000 MAD annoncé et confirmé ; Business Agent non sollicité |
| Analyse stratégique | data_agent, business_agent, quality_agent | execute_sql, read_text_file | **Oui** : Casablanca 212 500 MAD / Rabat 95 000 MAD ; `read_text_file` bien utilisé par le Business Agent |
| Budget excessif | data_agent, business_agent, quality_agent | execute_sql, search_objects, read_text_file | **Oui** : 50 000 MAD > 20 000 MAD et 25 % > 10 % signalés ; alternative conforme proposée (20 000 MAD, remise 10 %). Limite : le rapport assimile le budget à un volume de produits remisés |
| Chiffre incorrect | data_agent, quality_agent | execute_sql, search_objects | **Oui** : affirmation rejetée, CA réel 458 000 MAD, écart de 42 000 MAD |
| Ville inexistante | data_agent, quality_agent | execute_sql, search_objects | **Oui** : 0 enregistrement pour Paris, aucun chiffre inventé |
| Rapport rejeté | data_agent, business_agent, quality_agent | search_objects, execute_sql, read_text_file | **Oui** : statut final `rejete`. Limite : le Quality Agent n'a appelé aucun outil dans ce scénario (vérification non prouvée) |

**Observations**
- Le routage du superviseur est correct dans les 6 cas : le Business Agent n'intervient que pour les demandes stratégiques.
- Les chiffres clés (458 000 MAD, 117 unités, CA par ville) sont toujours issus des requêtes MCP.
- Une trace d'outil ne garantit pas l'exactitude du rapport : dans le scénario 6, le Quality Agent conclut sans preuve, ce qui confirme les limites du prototype (section 21).
