#!/usr/bin/env python3
"""
KVK Horeca Monitor
Dagelijkse monitoring van nieuwe horeca-inschrijvingen in het Nederlandse Handelsregister
"""

import csv
import json
import os
import time
from datetime import datetime, timedelta
from pathlib import Path
import requests
from typing import List, Dict, Set
import logging

# Configuratie
CSV_BESTAND = "horeca_inschrijvingen.csv"
STATE_BESTAND = "kvk_monitor_state.json"
LOG_BESTAND = "kvk_monitor.log"

# KVK API configuratie
KVK_API_BASE = "https://api.kvk.nl/api/v1"
# Let op: Voor productiegebruik heeft u een API key nodig van kvk.nl
# Registreer op: https://developers.kvk.nl/
KVK_API_KEY = os.getenv("KVK_API_KEY", "")  # Zet uw API key in een .env bestand

# SBI codes voor Horeca (Standaard Bedrijfsindeling)
HORECA_SBI_CODES = [
    "5610",  # Restaurants
    "5621",  # Catering
    "5629",  # Kantines en overige eetgelegenheden
    "5630",  # Cafés
    "561",   # Restaurants en mobiele eetgelegenheden
    "562",   # Catering en overige horeca
    "563",   # Cafés
]

# Logging configuratie
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_BESTAND),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class KVKHorecaMonitor:
    def __init__(self):
        self.csv_bestand = CSV_BESTAND
        self.state_bestand = STATE_BESTAND
        self.bekende_kvk_nummers = self._laad_bekende_kvk_nummers()
        self.nieuwe_inschrijvingen = []
        
    def _laad_bekende_kvk_nummers(self) -> Set[str]:
        """Laad alle bekende KVK nummers uit het CSV bestand"""
        bekende_nummers = set()
        
        if os.path.exists(self.csv_bestand):
            try:
                with open(self.csv_bestand, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        if row.get('kvk_nummer'):
                            bekende_nummers.add(row['kvk_nummer'])
                logger.info(f"Geladen: {len(bekende_nummers)} bekende KVK nummers")
            except Exception as e:
                logger.error(f"Fout bij laden bekende nummers: {e}")
        
        return bekende_nummers
    
    def _initialiseer_csv(self):
        """Maak CSV bestand aan met headers als het nog niet bestaat"""
        if not os.path.exists(self.csv_bestand):
            with open(self.csv_bestand, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    'kvk_nummer',
                    'bedrijfsnaam',
                    'adres',
                    'aanvullende_informatie',
                    'datum_toegevoegd'
                ])
            logger.info(f"CSV bestand aangemaakt: {self.csv_bestand}")
    
    def zoek_nieuwe_inschrijvingen_kvk_api(self) -> List[Dict]:
        """
        Zoek nieuwe horeca-inschrijvingen via de officiële KVK API
        Let op: Vereist een geldige API key
        """
        nieuwe_inschrijvingen = []
        
        if not KVK_API_KEY:
            logger.warning("Geen KVK API key gevonden. Gebruik omgevingsvariabele KVK_API_KEY")
            logger.info("Registreer voor een API key op: https://developers.kvk.nl/")
            return nieuwe_inschrijvingen
        
        headers = {
            "apikey": KVK_API_KEY,
            "Content-Type": "application/json"
        }
        
        # Zoek naar bedrijven geregistreerd in de laatste 7 dagen
        datum_vanaf = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
        
        for sbi_code in HORECA_SBI_CODES:
            try:
                # Zoek bedrijven met deze SBI code
                params = {
                    "sbiCode": sbi_code,
                    "startDate": datum_vanaf,
                    "pageSize": 100
                }
                
                url = f"{KVK_API_BASE}/zoeken"
                response = requests.get(url, headers=headers, params=params, timeout=30)
                
                if response.status_code == 200:
                    data = response.json()
                    bedrijven = data.get('resultaten', [])
                    
                    for bedrijf in bedrijven:
                        kvk_nummer = bedrijf.get('kvkNummer', '')
                        
                        # Check of dit een nieuwe inschrijving is
                        if kvk_nummer and kvk_nummer not in self.bekende_kvk_nummers:
                            nieuwe_inschrijvingen.append({
                                'kvk_nummer': kvk_nummer,
                                'bedrijfsnaam': bedrijf.get('handelsnaam', ''),
                                'adres': self._format_adres(bedrijf),
                                'sbi_code': sbi_code
                            })
                            logger.info(f"Nieuwe inschrijving gevonden: {kvk_nummer}")
                
                elif response.status_code == 401:
                    logger.error("KVK API authenticatie mislukt. Controleer uw API key.")
                    break
                else:
                    logger.warning(f"KVK API fout {response.status_code} voor SBI {sbi_code}")
                
                # Rate limiting: wacht tussen requests
                time.sleep(1)
                
            except Exception as e:
                logger.error(f"Fout bij zoeken SBI code {sbi_code}: {e}")
        
        return nieuwe_inschrijvingen
    
    def zoek_nieuwe_inschrijvingen_web_scraping(self) -> List[Dict]:
        """
        Alternatieve methode: zoek via publieke bronnen en web scraping
        Dit is een fallback als de KVK API niet beschikbaar is
        """
        nieuwe_inschrijvingen = []
        
        logger.info("Zoeken via publieke bronnen...")
        
        # Zoek via openkvk.nl (gratis alternatief)
        try:
            base_url = "https://openkvk.nl/api/v1/kvk/search"
            
            for sbi_code in HORECA_SBI_CODES:
                params = {
                    "sbi": sbi_code,
                    "limit": 100
                }
                
                response = requests.get(base_url, params=params, timeout=30)
                
                if response.status_code == 200:
                    data = response.json()
                    bedrijven = data.get('data', [])
                    
                    for bedrijf in bedrijven:
                        kvk_nummer = str(bedrijf.get('dossiernummer', ''))
                        
                        if kvk_nummer and kvk_nummer not in self.bekende_kvk_nummers:
                            nieuwe_inschrijvingen.append({
                                'kvk_nummer': kvk_nummer,
                                'bedrijfsnaam': bedrijf.get('handelsnaam', ''),
                                'adres': self._format_adres_openkvk(bedrijf),
                                'sbi_code': sbi_code
                            })
                
                time.sleep(1)  # Rate limiting
                
        except Exception as e:
            logger.error(f"Fout bij web scraping: {e}")
        
        return nieuwe_inschrijvingen
    
    def _format_adres(self, bedrijf: Dict) -> str:
        """Format adres van KVK API data"""
        adres_delen = []
        
        if 'straatnaam' in bedrijf:
            straat = bedrijf.get('straatnaam', '')
            huisnummer = bedrijf.get('huisnummer', '')
            toevoeging = bedrijf.get('huisnummerToevoeging', '')
            adres_delen.append(f"{straat} {huisnummer}{toevoeging}".strip())
        
        if 'postcode' in bedrijf:
            adres_delen.append(bedrijf.get('postcode', ''))
        
        if 'plaats' in bedrijf:
            adres_delen.append(bedrijf.get('plaats', ''))
        
        return ', '.join(filter(None, adres_delen))
    
    def _format_adres_openkvk(self, bedrijf: Dict) -> str:
        """Format adres van OpenKVK data"""
        adres = bedrijf.get('adres', {})
        if isinstance(adres, dict):
            delen = [
                adres.get('straatnaam', ''),
                str(adres.get('huisnummer', '')),
                adres.get('postcode', ''),
                adres.get('plaats', '')
            ]
            return ', '.join(filter(None, delen))
        return str(adres)
    
    def verzamel_aanvullende_informatie(self, bedrijf: Dict) -> str:
        """
        Verzamel aanvullende informatie over het bedrijf via web search
        Dit zou in een echte implementatie externe APIs gebruiken
        """
        kvk_nummer = bedrijf['kvk_nummer']
        bedrijfsnaam = bedrijf['bedrijfsnaam']
        
        info_delen = []
        
        # SBI code informatie
        if 'sbi_code' in bedrijf:
            sbi_omschrijving = self._get_sbi_omschrijving(bedrijf['sbi_code'])
            info_delen.append(f"Type: {sbi_omschrijving}")
        
        # Datum toegevoegd
        info_delen.append(f"Gevonden op: {datetime.now().strftime('%Y-%m-%d')}")
        
        # Hier zou je extra informatie kunnen toevoegen via:
        # - Website (indien beschikbaar in KVK data)
        # - Social media
        # - Review platforms
        # - etc.
        
        logger.info(f"Aanvullende info verzameld voor {bedrijfsnaam}")
        
        return " | ".join(info_delen)
    
    def _get_sbi_omschrijving(self, sbi_code: str) -> str:
        """Geef omschrijving van SBI code"""
        sbi_mapping = {
            "5610": "Restaurant",
            "5621": "Catering",
            "5629": "Kantine/Eetgelegenheid",
            "5630": "Café",
            "561": "Restaurant/Mobiele eetgelegenheid",
            "562": "Catering/Overige horeca",
            "563": "Café"
        }
        return sbi_mapping.get(sbi_code, "Horeca")
    
    def voeg_toe_aan_csv(self, inschrijvingen: List[Dict]):
        """Voeg nieuwe inschrijvingen toe aan CSV bestand"""
        if not inschrijvingen:
            logger.info("Geen nieuwe inschrijvingen om toe te voegen")
            return
        
        self._initialiseer_csv()
        
        with open(self.csv_bestand, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            for bedrijf in inschrijvingen:
                aanvullende_info = self.verzamel_aanvullende_informatie(bedrijf)
                
                row = [
                    bedrijf['kvk_nummer'],
                    bedrijf['bedrijfsnaam'],
                    bedrijf['adres'],
                    aanvullende_info,
                    datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                ]
                
                writer.writerow(row)
                self.bekende_kvk_nummers.add(bedrijf['kvk_nummer'])
        
        logger.info(f"{len(inschrijvingen)} nieuwe inschrijvingen toegevoegd aan CSV")
    
    def run(self):
        """Voer de monitoring uit"""
        logger.info("=== KVK Horeca Monitor gestart ===")
        
        # Probeer eerst de officiële KVK API
        nieuwe_inschrijvingen = self.zoek_nieuwe_inschrijvingen_kvk_api()
        
        # Als de API niet beschikbaar is, gebruik web scraping
        if not nieuwe_inschrijvingen and not KVK_API_KEY:
            nieuwe_inschrijvingen = self.zoek_nieuwe_inschrijvingen_web_scraping()
        
        # Voeg nieuwe inschrijvingen toe aan CSV
        if nieuwe_inschrijvingen:
            self.voeg_toe_aan_csv(nieuwe_inschrijvingen)
            logger.info(f"✓ Totaal {len(nieuwe_inschrijvingen)} nieuwe horeca-inschrijvingen gevonden")
        else:
            logger.info("Geen nieuwe inschrijvingen gevonden")
        
        logger.info("=== KVK Horeca Monitor voltooid ===")


def main():
    """Main functie"""
    try:
        monitor = KVKHorecaMonitor()
        monitor.run()
    except KeyboardInterrupt:
        logger.info("Monitor gestopt door gebruiker")
    except Exception as e:
        logger.error(f"Onverwachte fout: {e}", exc_info=True)


if __name__ == "__main__":
    main()
