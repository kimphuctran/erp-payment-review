# Vérification des paiements dans un ERP

[English](README.md) · **Français** · [Nederlands](README.nl.md) · [Tiếng Việt](README.vi.md)

**Kim Phuc Tran · 2026**

*When Should an ERP Payment Review List Change? Human Verification, Supplier Continuity and the Value of Revising Cyber-Risk Decisions*

L’équipe dispose encore de huit vérifications humaines après les contrôles obligatoires. Comment les répartir entre 48 paiements ? Le simulateur compare la liste actuelle aux révisions possibles. Il recommande une modification si la borne inférieure du gain espéré est strictement positive pour le budget d’incertitude commun. Chaque liste respecte la capacité, le nombre maximal de remplacements et la protection des fournisseurs critiques.

![Simulation sur un lot synthétique](docs/images/payment-review.png)

## Tester un échange

Ouvrez `index.html` dans un navigateur moderne ou lancez `python -m http.server 8000` dans ce dossier. Modifiez le budget d’incertitude, le plafond de remplacements ou l’efficacité supposée de la vérification. Le simulateur fonctionne hors ligne.

Dans le lot initial, les paiements **24 et 38** remplacent les **11 et 16**. Le gain nominal de 549,36 € diminué d’une marge de 452,52 € donne une borne inférieure conditionnelle de **96,84 €**. Aucun remplacement isolé ne franchit ce seuil de rentabilité au même budget. La liste conserve un fournisseur critique.

## Reproduire et vérifier les calculs

```bash
python -m pip install -r requirements.txt
python verify.py
python reproduce.py
```

`verify.py` compare la solution à l’énumération exhaustive de petits cas. `reproduce.py` régénère l’étude simulée et les comparaisons appariées, ce qui demande beaucoup plus de temps que l’exemple interactif.

- `experiment.py` génère les risques, sépare ajustement et calibration puis évalue les règles de décision.
- `feedback.py` étudie l’estimation de l’effet des vérifications.
- `figures.py` trace les figures à partir des CSV.
- `js/model.js` applique la règle dans le navigateur aux données de `js/example.js`.

```bash
node tests/model.test.js
```

Les vérifications Python et le calcul du navigateur ont été exécutés séparément. La borne dépend de l’ensemble d’incertitude retenu. Les montants sont simulés. Le logiciel ne contient aucune transaction réelle ni aucun identifiant bancaire, ne se connecte à aucun ERP de production et ne valide aucun paiement.

[Consulter l’étude distincte sur les audits groupés](pooled-audits/README.fr.md)
