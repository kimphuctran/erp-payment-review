# Wanneer moet de controlelijst voor ERP-betalingen veranderen? Samengevoegde audits en grenzen aan incidentverliezen

[English](README.md) · [Français](README.fr.md) · **Nederlands** · [Tiếng Việt](README.vi.md)

**Kim Phuc Tran** · **In beoordeling**

[Dashboard downloaden](https://github.com/kimphuctran/erp-payment-review/raw/refs/heads/master/pooled-audits/index.html) · [Modellen](results/score_limits.csv) · [Gepaarde vergelijking](results/score_paired.csv) · [Audits](results/heterogeneity.csv) · [Grenzen](results/guard.csv)

Het team heeft 8 van de 48 betalingen voor controle geselecteerd. Is het zinvol een plek aan een andere betaling toe te wijzen? Lagere controlekosten kunnen samengaan met een hoger verwacht verlies door fraude. Open na het downloaden `index.html`. In de vier offline weergaven kunt u het model, het verschil in slaagkans en de toegestane stijging van het verwachte verlies wijzigen. De simulator kan geen betaling goedkeuren.

[![Zes modellen, 4.000 gesimuleerde batches](dashboard.jpg)](https://github.com/kimphuctran/erp-payment-review/raw/refs/heads/master/pooled-audits/index.html)

## Betalingen selecteren

Alle zes methoden streven naar nul toename van het verwachte incidentverlies op dezelfde 4.000 gesimuleerde batches in 40 onafhankelijke herhalingen. De laatste twee gebruiken hetzelfde correct gespecificeerde logistische model.

| Methode | Gewijzigde lijsten | Hoger verwacht incidentverlies | Hogere verwachte totale kosten | Gemiddelde winst per batch |
| --- | ---: | ---: | ---: | ---: |
| 5 klassen | 1.097 | 477 | 368 | € 37,47 |
| 10 klassen | 107 | 25 | 20 | € 8,14 |
| 20 klassen | 1 | 0 | 0 | € 0,19 |
| Weggelaten interactie | 0 | 0 | 0 | € 0,00 |
| Afzonderlijke grenzen | 17 | 0 | 0 | € 2,75 |
| Grens per paar | 162 | 0 | 0 | € 20,35 |

Bij vijf klassen stijgt het verwachte incidentverlies bij 43,5% van de wijzigingen. De optimalisatie voegt betalingen toe met een lager risico dan het klassengemiddelde en verwijdert betalingen met een hoger risico. Fijnere klassen leveren minder waarnemingen per schatting op.

Beide betalingen hangen af van dezelfde geschatte parameters. De grens per paar verwerkt die gedeelde schattingsfout in de risicoverhouding. Elke haalbare enkelvoudige wissel wordt vergeleken met de beste lijst op basis van afzonderlijke intervallen. De gepaarde gemiddelde verbetering bedraagt **€ 17,61 per batch**, inclusief ongewijzigde batches. Het 95%-Monte-Carlo-interval loopt van € 9,97 tot € 25,24. Bij de 162 wijzigingen is geen hoger verwacht incidentverlies vastgesteld. Dit hangt af van het model en stabiele auditomstandigheden.

## Drie andere weergaven

- **Eén wissel.** Bij een gezamenlijk slaagpercentage van 70% daalt de winst van € 580 naar −€ 200 als het verschil van −40 naar +40 procentpunten gaat. Bij gelijke kansen is de nettowinst € 190 maar stijgt het verwachte verlies met € 70. Vergelijk grenzen van € 0 en € 100.
- **Audits.** Zes beleidsregels en drie groepsspecifieke scenario’s laten zien dat dezelfde 473 beslissingen onder de aanname van gelijke kansen een positieve of negatieve gemiddelde winst kunnen opleveren.
- **Grenzen.** De aanvullende stresstest gebruikt alleen de bedragen en maanden van [219 openbare betalingen](SOURCES.csv). Incidenten, controles en uitkomsten zijn gesimuleerd. De proeven in euro’s en ponden hebben verschillende ontwerpen.

De laatste twee experimenten hebben 80 onafhankelijke herhalingen. De enkele wissel wordt direct berekend. De overige weergaven kunnen de ingebouwde gegevens naar CSV exporteren.

## Reproduceren met Python 3.12

```bash
python -m pip install -r requirements.txt
python reproduce.py
python refresh_interface.py
```

In een schone omgeving installeren deze opdrachten de vastgelegde versies, maken ze 43 bestanden en zes figuren opnieuw aan en werken ze het offline dashboard bij. De simulator in de hoofdmap blijft onafhankelijk.

Controleer de resultaten met `python check_pair.py` en `node interface.test.cjs`. Python berekent het verschil over 40 herhalingen, controleert 100.000 ongelijkheden voor risicoverhoudingen en test 250 wissels met elk 256 trekkingen.

- [continuous_limits.py](continuous_limits.py) · [check_pair.py](check_pair.py) — grenzen en gepaarde vergelijkingen
- [route.py](route.py) · [check_route.py](check_route.py) — zoeken onder beperkingen
- [audited.py](audited.py) · [heterogeneity.py](heterogeneity.py) · [guard.py](guard.py) — audits en grenzen
- [common_tiers.py](common_tiers.py) · [exact_tier.py](exact_tier.py) — risicoklassen
- [robustness.py](robustness.py) · [extended.py](extended.py) — robuustheid en dekking
- [threshold.py](threshold.py) · [paired_limits.py](paired_limits.py) — drempels
- [matched_timing.py](matched_timing.py) · [milp_checks.py](milp_checks.py) — rekentijd en oplosser
- [outputs.csv](outputs.csv) · [SOURCES.csv](SOURCES.csv) — resultaten en herkomst
