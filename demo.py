#!/usr/bin/env python3
"""
Demo script voor KVK Horeca Monitor
Test de functionaliteit met voorbeeld data
"""

import csv
from datetime import datetime

def maak_demo_csv():
    """Maak een demo CSV bestand met voorbeeld horeca-inschrijvingen"""
    
    demo_bestand = "horeca_inschrijvingen_demo.csv"
    
    voorbeeld_data = [
        {
            'kvk_nummer': '12345678',
            'bedrijfsnaam': 'Restaurant De Gouden Vork',
            'adres': 'Kalverstraat 123, 1012 NX Amsterdam',
            'aanvullende_informatie': 'Type: Restaurant | Gevonden op: 2026-02-09 | Specialiteit: Frans',
            'datum_toegevoegd': '2026-02-09 09:15:30'
        },
        {
            'kvk_nummer': '87654321',
            'bedrijfsnaam': 'Café Het Bruine Paard',
            'adres': 'Oudegracht 45, 3511 AB Utrecht',
            'aanvullende_informatie': 'Type: Café | Gevonden op: 2026-02-09',
            'datum_toegevoegd': '2026-02-09 09:16:45'
        },
        {
            'kvk_nummer': '11223344',
            'bedrijfsnaam': 'Catering Smakelijk BV',
            'adres': 'Bedrijvenweg 78, 3044 AL Rotterdam',
            'aanvullende_informatie': 'Type: Catering | Gevonden op: 2026-02-09 | Specialiteit: Zakelijk',
            'datum_toegevoegd': '2026-02-09 09:17:20'
        },
        {
            'kvk_nummer': '99887766',
            'bedrijfsnaam': 'Lunchroom De Zon',
            'adres': 'Markt 12, 5611 EC Eindhoven',
            'aanvullende_informatie': 'Type: Kantine/Eetgelegenheid | Gevonden op: 2026-02-09',
            'datum_toegevoegd': '2026-02-09 09:18:05'
        },
        {
            'kvk_nummer': '55667788',
            'bedrijfsnaam': 'Eetcafé De Wandelaar',
            'adres': 'Herestraat 89, 9711 EP Groningen',
            'aanvullende_informatie': 'Type: Restaurant/Café | Gevonden op: 2026-02-09',
            'datum_toegevoegd': '2026-02-09 09:19:15'
        }
    ]
    
    # Schrijf naar CSV
    with open(demo_bestand, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ['kvk_nummer', 'bedrijfsnaam', 'adres', 'aanvullende_informatie', 'datum_toegevoegd']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        
        writer.writeheader()
        writer.writerows(voorbeeld_data)
    
    print(f"✓ Demo CSV bestand aangemaakt: {demo_bestand}")
    print(f"✓ Aantal voorbeelden: {len(voorbeeld_data)}")
    print("\nVoorbeeld van de data:")
    print("-" * 80)
    
    # Toon eerste rij als voorbeeld
    eerste = voorbeeld_data[0]
    print(f"KVK nummer: {eerste['kvk_nummer']}")
    print(f"Bedrijfsnaam: {eerste['bedrijfsnaam']}")
    print(f"Adres: {eerste['adres']}")
    print(f"Info: {eerste['aanvullende_informatie']}")
    print(f"Datum: {eerste['datum_toegevoegd']}")
    print("-" * 80)
    
    return demo_bestand

def lees_csv(bestandsnaam):
    """Lees en toon inhoud van CSV bestand"""
    print(f"\n📊 Inhoud van {bestandsnaam}:\n")
    
    with open(bestandsnaam, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        for i, row in enumerate(reader, 1):
            print(f"{i}. {row['bedrijfsnaam']}")
            print(f"   KVK: {row['kvk_nummer']}")
            print(f"   Adres: {row['adres']}")
            print(f"   Info: {row['aanvullende_informatie']}")
            print()

def test_functionaliteit():
    """Test de belangrijkste functies"""
    print("=" * 80)
    print("KVK HORECA MONITOR - DEMO")
    print("=" * 80)
    print()
    
    # Maak demo bestand
    bestand = maak_demo_csv()
    
    # Lees en toon inhoud
    lees_csv(bestand)
    
    print("=" * 80)
    print("DEMO VOLTOOID")
    print("=" * 80)
    print()
    print("Volgende stappen:")
    print("1. Configureer uw KVK API key in .env bestand")
    print("2. Voer uit: python3 kvk_horeca_monitor.py")
    print("3. Of start scheduler: python3 kvk_scheduler.py")
    print()
    print("Zie README.md voor volledige instructies.")
    print()

if __name__ == "__main__":
    test_functionaliteit()
