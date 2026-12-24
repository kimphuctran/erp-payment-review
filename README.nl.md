# Betalingen controleren in een ERP-systeem

[English](README.md) · [Français](README.fr.md) · **Nederlands** · [Tiếng Việt](README.vi.md)

**Kim Phuc Tran · 2026**

*When Should an ERP Payment Review List Change? Human Verification, Supplier Continuity and the Value of Revising Cyber-Risk Decisions*

Na de verplichte controles kan het team nog acht betalingen handmatig controleren. Welke van de 48 betalingen komen daarvoor in aanmerking? De simulator vergelijkt de huidige lijst met haalbare wijzigingen. Een wijziging wordt aanbevolen als de ondergrens van de verwachte winst bij het gedeelde onzekerheidsbudget strikt positief is. Elke lijst respecteert de capaciteit, het maximale aantal vervangingen en de bescherming van kritieke leveranciers.

![Simulatie met een synthetische reeks betalingen](docs/images/payment-review.png)

## Een wissel testen

Open `index.html` in een moderne browser of voer `python -m http.server 8000` uit in deze map. Wijzig het onzekerheidsbudget, het maximumaantal vervangingen of het veronderstelde effect van een controle. De simulator werkt offline.

In het eerste voorbeeld vervangen betalingen **24 en 38** de betalingen **11 en 16**. De nominale winst van € 549,36 min de onzekerheidsmarge van € 452,52 geeft een voorwaardelijke ondergrens van **€ 96,84**. Geen enkele afzonderlijke wissel heeft bij hetzelfde budget een positieve ondergrens. Het aantal kritieke leveranciers blijft één.

## Berekeningen reproduceren en controleren

```bash
python -m pip install -r requirements.txt
python verify.py
python reproduce.py
```

`verify.py` vergelijkt de oplossing met volledige enumeratie voor kleine gevallen. `reproduce.py` herhaalt de simulatie en de gepaarde vergelijkingen. Dat kost veel meer rekentijd dan het interactieve voorbeeld.

- `experiment.py` genereert risico’s, scheidt schatting en kalibratie en evalueert de beslisregels.
- `feedback.py` onderzoekt hoe het effect van controles kan worden geschat.
- `figures.py` maakt figuren uit de CSV-bestanden.
- `js/model.js` past in de browser de regel toe op de gegevens uit `js/example.js`.

```bash
node tests/model.test.js
```

De Python-controles en het rekenvoorbeeld in de browser zijn afzonderlijk uitgevoerd. De ondergrens hangt af van de gekozen onzekerheidsverzameling. De bedragen zijn gesimuleerd. De software bevat geen echte transacties of bankgegevens, is niet gekoppeld aan een operationeel ERP-systeem en keurt geen betalingen goed.

[Bekijk de afzonderlijke studie over samengevoegde audits](pooled-audits/README.nl.md)
