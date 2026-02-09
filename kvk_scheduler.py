#!/usr/bin/env python3
"""
KVK Monitor Scheduler
Plant dagelijkse uitvoering van de KVK Horeca Monitor
"""

import schedule
import time
import subprocess
import logging
from datetime import datetime

LOG_BESTAND = "kvk_scheduler.log"

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_BESTAND),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def voer_monitor_uit():
    """Voer de KVK monitor uit"""
    logger.info("Start dagelijkse KVK monitor uitvoering...")
    
    try:
        # Voer het monitor script uit
        result = subprocess.run(
            ['python3', 'kvk_horeca_monitor.py'],
            capture_output=True,
            text=True,
            timeout=300  # 5 minuten timeout
        )
        
        if result.returncode == 0:
            logger.info("Monitor succesvol uitgevoerd")
            logger.info(f"Output: {result.stdout}")
        else:
            logger.error(f"Monitor gefaald met code {result.returncode}")
            logger.error(f"Error: {result.stderr}")
            
    except subprocess.TimeoutExpired:
        logger.error("Monitor timeout na 5 minuten")
    except Exception as e:
        logger.error(f"Fout bij uitvoeren monitor: {e}")


def main():
    """Main scheduler functie"""
    logger.info("=== KVK Monitor Scheduler gestart ===")
    logger.info("Monitor draait dagelijks om 09:00")
    
    # Plan dagelijkse uitvoering om 09:00
    schedule.every().day.at("09:00").do(voer_monitor_uit)
    
    # Optioneel: voer direct uit bij start
    logger.info("Eerste uitvoering bij start...")
    voer_monitor_uit()
    
    # Blijf draaien
    while True:
        try:
            schedule.run_pending()
            time.sleep(60)  # Check elke minuut
        except KeyboardInterrupt:
            logger.info("Scheduler gestopt door gebruiker")
            break
        except Exception as e:
            logger.error(f"Scheduler fout: {e}")
            time.sleep(60)


if __name__ == "__main__":
    main()
