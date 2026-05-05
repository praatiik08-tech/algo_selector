import schedule
import time
from core.instrument_downloader import download_instruments
from config.settings import DOWNLOAD_TIME

def job():
    download_instruments()

schedule.every().day.at(DOWNLOAD_TIME).do(job)

print("Scheduler started...")

while True:
    schedule.run_pending()
    time.sleep(60)