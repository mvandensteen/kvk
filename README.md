# KVK Horeca Monitor 🍽️

Automatische dagelijkse monitoring van nieuwe horeca-inschrijvingen in het Nederlandse Handelsregister (KVK).

## Functionaliteit

Deze tool:
- ✅ Zoekt dagelijks naar nieuwe horeca-inschrijvingen in het KVK Handelsregister
- ✅ Detecteert automatisch alleen **nieuwe** inschrijvingen (voorkomt duplicaten)
- ✅ Verzamelt aanvullende bedrijfsinformatie
- ✅ Exporteert naar CSV bestand met kolommen:
  - KVK nummer
  - Bedrijfsnaam
  - Adres
  - Aanvullende informatie
  - Datum toegevoegd
- ✅ Draait volledig automatisch met dagelijkse scheduler

## Installatie

### 1. Vereisten

- Python 3.8 of hoger
- pip (Python package manager)

### 2. Dependencies installeren

```bash
pip install -r requirements.txt
```

Of handmatig:
```bash
pip install requests schedule python-dotenv
```

### 3. KVK API Key verkrijgen (aanbevolen)

Voor de beste resultaten heeft u een gratis KVK API key nodig:

1. Ga naar https://developers.kvk.nl/
2. Registreer een gratis account
3. Vraag een API key aan voor de "Zoeken API"
4. Kopieer de API key

### 4. Configuratie

Maak een `.env` bestand in de projectmap:

```bash
cp .env.example .env
```

Bewerk het `.env` bestand en voeg uw API key toe:

```
KVK_API_KEY=uw_api_key_hier
```

**Let op:** Zonder API key gebruikt de tool een alternatieve gratis databron (OpenKVK), maar dit kan minder actueel zijn.

## Gebruik

### Optie 1: Eenmalige handmatige uitvoering

Voor een enkele scan:

```bash
python3 kvk_horeca_monitor.py
```

Dit zal:
- Zoeken naar nieuwe horeca-inschrijvingen
- Resultaten opslaan in `horeca_inschrijvingen.csv`
- Logs schrijven naar `kvk_monitor.log`

### Optie 2: Automatische dagelijkse uitvoering (aanbevolen)

Voor continue monitoring die elke dag om 09:00 draait:

```bash
python3 kvk_scheduler.py
```

Dit script:
- Draait continu op de achtergrond
- Voert elke dag om 09:00 automatisch een scan uit
- Logt activiteit naar `kvk_scheduler.log`

### Optie 3: Systemd service (Linux/Ubuntu)

Voor productiegebruik kunt u de monitor als systeemdienst instellen:

1. Maak een service bestand:

```bash
sudo nano /etc/systemd/system/kvk-monitor.service
```

2. Voeg toe:

```ini
[Unit]
Description=KVK Horeca Monitor
After=network.target

[Service]
Type=simple
User=jouw_gebruikersnaam
WorkingDirectory=/pad/naar/kvk-monitor
ExecStart=/usr/bin/python3 /pad/naar/kvk-monitor/kvk_scheduler.py
Restart=always
RestartSec=60

[Install]
WantedBy=multi-user.target
```

3. Activeer de service:

```bash
sudo systemctl daemon-reload
sudo systemctl enable kvk-monitor
sudo systemctl start kvk-monitor
```

4. Controleer status:

```bash
sudo systemctl status kvk-monitor
```

### Optie 4: Cron job (alternatief)

Voor dagelijkse uitvoering via cron:

```bash
crontab -e
```

Voeg toe (voor dagelijks om 09:00):

```
0 9 * * * cd /pad/naar/kvk-monitor && /usr/bin/python3 kvk_horeca_monitor.py
```

## Output Bestanden

De tool genereert de volgende bestanden:

### horeca_inschrijvingen.csv
Hoofddatabase met alle gevonden inschrijvingen:
```csv
kvk_nummer,bedrijfsnaam,adres,aanvullende_informatie,datum_toegevoegd
12345678,Restaurant De Smaak,Hoofdstraat 1, 1234AB Amsterdam,Type: Restaurant | Gevonden op: 2026-02-09,2026-02-09 10:30:15
```

### kvk_monitor.log
Gedetailleerde logging van alle scans:
```
2026-02-09 09:00:01 - INFO - === KVK Horeca Monitor gestart ===
2026-02-09 09:00:15 - INFO - Nieuwe inschrijving gevonden: 12345678
2026-02-09 09:00:20 - INFO - ✓ Totaal 5 nieuwe horeca-inschrijvingen gevonden
```

### kvk_monitor_state.json
Interne state tracking (automatisch beheerd)

## Horeca Categorieën

De tool monitort de volgende SBI-codes (Standaard Bedrijfsindeling):

- **5610** - Restaurants
- **5621** - Catering
- **5629** - Kantines en overige eetgelegenheden  
- **5630** - Cafés
- **561** - Restaurants en mobiele eetgelegenheden
- **562** - Catering en overige horeca
- **563** - Cafés

## Duplicaten Preventie

De tool houdt automatisch bij welke KVK nummers al zijn toegevoegd:
- Bij elke scan wordt het bestaande CSV bestand gelezen
- Alleen nieuwe KVK nummers worden toegevoegd
- Geen handmatige actie vereist

## Aanvullende Informatie

Voor elk bedrijf verzamelt de tool automatisch:
- Type horeca-activiteit (op basis van SBI code)
- Datum van detectie
- In de toekomst uitbreidbaar met:
  - Website informatie
  - Social media profielen
  - Review scores
  - Contact gegevens

## Troubleshooting

### "Geen KVK API key gevonden"
- Controleer of `.env` bestand bestaat
- Controleer of `KVK_API_KEY` correct is ingesteld
- Tool zal automatisch terugvallen op gratis databronnen

### "Geen nieuwe inschrijvingen gevonden"
- Dit is normaal als er vandaag geen nieuwe inschrijvingen zijn
- KVK registraties zijn niet dagelijks
- Controleer logs voor meer details

### CSV bestand niet aangemaakt
- Controleer schrijfrechten in de map
- Bekijk `kvk_monitor.log` voor foutmeldingen

### Scheduler stopt onverwacht
- Gebruik systemd service voor productie (zie boven)
- Controleer logs in `kvk_scheduler.log`

## Geavanceerd Gebruik

### Tijd van uitvoering aanpassen

Bewerk `kvk_scheduler.py`, regel 47:

```python
# Wijzig "09:00" naar gewenste tijd
schedule.every().day.at("14:30").do(voer_monitor_uit)
```

### Meerdere scans per dag

```python
schedule.every().day.at("09:00").do(voer_monitor_uit)
schedule.every().day.at("15:00").do(voer_monitor_uit)
```

### Zoekperiode aanpassen

Bewerk `kvk_horeca_monitor.py`, regel 94:

```python
# Wijzig 7 dagen naar gewenste periode
datum_vanaf = (datetime.now() - timedelta(days=14)).strftime("%Y-%m-%d")
```

## Data Privacy & GDPR

Deze tool verzamelt alleen publieke bedrijfsgegevens uit het Handelsregister.
- Alle data is openbaar beschikbaar via KVK
- Geen persoonlijke data van individuen
- Alleen bedrijfsinformatie

## Licentie

Dit project is bedoeld voor legitiem zakelijk gebruik voor marktonderzoek en business development.

## Support

Bij vragen of problemen:
1. Controleer eerst de logs (`kvk_monitor.log`)
2. Verifieer uw KVK API key
3. Controleer de KVK API documentatie: https://developers.kvk.nl/

## Versie

Versie 1.0.0 - Februari 2026

---

**Veel succes met het monitoren van nieuwe horeca-inschrijvingen! 🚀**
