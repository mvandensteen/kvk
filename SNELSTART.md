# 🚀 Snelstart Gids - KVK Horeca Monitor

## In 5 minuten aan de slag

### Stap 1: Download en installeer (1 minuut)

```bash
# Maak installatie script uitvoerbaar
chmod +x install.sh

# Voer installatie uit
./install.sh
```

### Stap 2: Configureer API key (2 minuten)

1. Ga naar https://developers.kvk.nl/
2. Registreer gratis account
3. Vraag API key aan
4. Bewerk `.env` bestand:

```bash
nano .env
```

Voeg toe:
```
KVK_API_KEY=jouw_api_key_hier
```

**Optioneel:** Zonder API key werkt de tool ook, maar met minder actuele data.

### Stap 3: Test (1 minuut)

```bash
# Voer één keer uit
python3 kvk_horeca_monitor.py
```

Controleer output:
- `horeca_inschrijvingen.csv` - Resultaten
- `kvk_monitor.log` - Logging

### Stap 4: Automatiseer (1 minuut)

```bash
# Start dagelijkse automatische monitoring
python3 kvk_scheduler.py
```

De monitor draait nu elke dag om 09:00!

## Wat gebeurt er automatisch?

✅ **Elke dag om 09:00:**
- Zoekt naar nieuwe horeca-inschrijvingen
- Detecteert automatisch alleen nieuwe bedrijven
- Verzamelt aanvullende informatie
- Voegt toe aan CSV bestand

✅ **Geen duplicaten:**
- Houdt automatisch bij welke bedrijven al bekend zijn
- Voegt alleen nieuwe toe

✅ **Complete informatie:**
- KVK nummer
- Bedrijfsnaam
- Volledig adres
- Type horeca
- Datum gevonden

## Praktisch gebruik

### Bekijk resultaten
```bash
# In Excel/LibreOffice/Google Sheets
open horeca_inschrijvingen.csv
```

### Check logs
```bash
# Laatste activiteit
tail -f kvk_monitor.log
```

### Stop monitoring
```bash
# Druk Ctrl+C in terminal waar scheduler draait
```

## Tips

💡 **Beste praktijken:**
- Laat de scheduler continu draaien op een server/VPS
- Backup het CSV bestand regelmatig
- Check wekelijks de logs voor errors

💡 **Voor productie:**
- Gebruik systemd service (zie README.md)
- Zet up automatische backups
- Monitor de logs

## Hulp nodig?

📖 Volledige documentatie: `README.md`
🐛 Problemen? Check: `kvk_monitor.log`
❓ Vragen over API: https://developers.kvk.nl/

---

**Klaar! De monitor draait nu automatisch. 🎉**
