#!/bin/bash

# KVK Horeca Monitor - Installatie Script
# Dit script helpt bij het opzetten van de monitor

echo "=================================="
echo "KVK Horeca Monitor - Installatie"
echo "=================================="
echo ""

# Check Python versie
echo "Controleren Python versie..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python versie: $python_version"
echo ""

# Installeer dependencies
echo "Installeren van Python dependencies..."
pip3 install -r requirements.txt
echo "✓ Dependencies geïnstalleerd"
echo ""

# Maak .env bestand aan als deze nog niet bestaat
if [ ! -f .env ]; then
    echo "Aanmaken .env configuratiebestand..."
    cp .env.example .env
    echo "✓ .env bestand aangemaakt"
    echo ""
    echo "⚠️  BELANGRIJK: Bewerk .env en voeg uw KVK API key toe!"
    echo "   Verkrijg een gratis API key op: https://developers.kvk.nl/"
    echo ""
else
    echo "✓ .env bestand bestaat al"
    echo ""
fi

# Maak scripts uitvoerbaar
echo "Scripts uitvoerbaar maken..."
chmod +x kvk_horeca_monitor.py
chmod +x kvk_scheduler.py
chmod +x demo.py
echo "✓ Scripts zijn nu uitvoerbaar"
echo ""

# Voer demo uit
echo "Wilt u de demo uitvoeren om de functionaliteit te testen? (j/n)"
read -r antwoord
if [ "$antwoord" = "j" ] || [ "$antwoord" = "J" ]; then
    echo ""
    python3 demo.py
fi

echo ""
echo "=================================="
echo "Installatie voltooid! ✓"
echo "=================================="
echo ""
echo "Volgende stappen:"
echo "1. Bewerk .env en voeg uw KVK API key toe"
echo "2. Test met: python3 kvk_horeca_monitor.py"
echo "3. Start automatische monitoring: python3 kvk_scheduler.py"
echo ""
echo "Voor systemd service installatie, zie README.md"
echo ""
