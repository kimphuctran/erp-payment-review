# Quand réviser la liste des paiements à vérifier dans un ERP ? Audits groupés et limites de pertes liées aux incidents

[English](README.md) · **Français** · [Nederlands](README.nl.md) · [Tiếng Việt](README.vi.md)

**Kim Phuc Tran** · **En cours d’évaluation**

[Télécharger le tableau de bord](https://github.com/kimphuctran/erp-payment-review/raw/refs/heads/master/pooled-audits/index.html) · [Modèles](results/score_limits.csv) · [Comparaison appariée](results/score_paired.csv) · [Audits](results/heterogeneity.csv) · [Limites](results/guard.csv)

La trésorerie a sélectionné 8 paiements sur 48. Faut-il déplacer un contrôle ? Une économie sur les frais de vérification peut s’accompagner d’une hausse de la perte attendue en cas de fraude. Ouvrez `index.html` après téléchargement. Les quatre vues hors ligne permettent de modifier le modèle, l’écart d’efficacité ou la hausse admissible de la perte attendue. Le simulateur ne peut approuver aucun paiement.

[![Six modèles, 4 000 lots simulés](dashboard.jpg)](https://github.com/kimphuctran/erp-payment-review/raw/refs/heads/master/pooled-audits/index.html)

## Choix des paiements

Les six méthodes visent une hausse nulle de la perte attendue liée aux incidents sur les mêmes 4 000 lots simulés en 40 répétitions indépendantes. Les deux dernières utilisent le même modèle logistique correctement spécifié.

| Méthode | Listes modifiées | Perte attendue en hausse | Coût total attendu en hausse | Gain moyen par lot |
| --- | ---: | ---: | ---: | ---: |
| 5 classes | 1 097 | 477 | 368 | 37,47 € |
| 10 classes | 107 | 25 | 20 | 8,14 € |
| 20 classes | 1 | 0 | 0 | 0,19 € |
| Interaction omise | 0 | 0 | 0 | 0,00 € |
| Bornes individuelles | 17 | 0 | 0 | 2,75 € |
| Borne par paire | 162 | 0 | 0 | 20,35 € |

Avec cinq classes, la perte attendue augmente dans 43,5 % des révisions. L’optimiseur ajoute des paiements moins risqués que la moyenne de leur classe et retire des paiements plus risqués. Affiner les classes réduit le nombre d’observations disponibles pour estimer chaque risque.

Les deux paiements dépendent des mêmes paramètres estimés. La borne par paire tient compte de cette erreur commune dans le rapport des risques. Elle compare chaque échange simple admissible à la meilleure liste obtenue avec les intervalles individuels. L’amélioration moyenne appariée est de **17,61 € par lot**, y compris les lots inchangés, avec un intervalle Monte-Carlo à 95 % de 9,97 à 25,24 €. Aucune hausse de perte attendue n’a été observée sur les 162 révisions. Ce résultat dépend du modèle et de la stabilité des conditions d’audit.

## Trois autres vues

- **Échange unique.** À 70 % de réussite globale, le gain passe de 580 € à −200 € lorsque l’écart passe de −40 à +40 points. À efficacité égale, le gain net est de 190 € mais la perte attendue augmente de 70 €. Comparez des plafonds de 0 et 100 €.
- **Audits.** Six politiques et trois scénarios par groupe montrent que les mêmes 473 décisions prises sous l’hypothèse d’égalité peuvent produire un gain moyen positif ou négatif.
- **Limites.** Le test complémentaire reprend seulement les montants et les mois de [219 paiements publics](SOURCES.csv). Incidents, vérifications et résultats sont simulés. Les expériences en euros et en livres suivent des protocoles distincts.

Les deux dernières expériences ont 80 répétitions indépendantes. L’échange unique est calculé en direct. Les autres vues exportent leurs données intégrées en CSV.

## Reproduction avec Python 3.12

```bash
python -m pip install -r requirements.txt
python reproduce.py
python refresh_interface.py
```

Dans un environnement propre, ces commandes installent les versions fixées, régénèrent 43 fichiers et six figures, puis actualisent le tableau de bord autonome. Le simulateur du dossier parent reste indépendant.

Vérifications rapides avec `python check_pair.py` et `node interface.test.cjs`. Python recalcule la différence sur 40 répétitions, vérifie 100 000 inégalités de rapport de risques et teste 250 échanges sur 256 tirages chacun.

- [continuous_limits.py](continuous_limits.py) · [check_pair.py](check_pair.py) — bornes et comparaisons appariées
- [route.py](route.py) · [check_route.py](check_route.py) — recherche sous contraintes
- [audited.py](audited.py) · [heterogeneity.py](heterogeneity.py) · [guard.py](guard.py) — audits et limites
- [common_tiers.py](common_tiers.py) · [exact_tier.py](exact_tier.py) — classes de risque
- [robustness.py](robustness.py) · [extended.py](extended.py) — robustesse et couverture
- [threshold.py](threshold.py) · [paired_limits.py](paired_limits.py) — seuils
- [matched_timing.py](matched_timing.py) · [milp_checks.py](milp_checks.py) — durées et solveur
- [outputs.csv](outputs.csv) · [SOURCES.csv](SOURCES.csv) — résultats et provenance
