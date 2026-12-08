import json
import csv
import datetime
import requests
import boto3
from botocore.exceptions import ClientError

BUCKET_NAME = "aws-lab2-litsman"
JSON_FILE = "nbu_rates_2022.json"
CSV_FILE = "nbu_rates_2022.csv"
TARGET_CURRENCIES = {"USD", "EUR"}

start_date = datetime.date(2022, 1, 1)
end_date = datetime.date(2022, 12, 31)
current_date = start_date
all_records = []
print("Завантаження даних з API НБУ за 2022 рік...")
while current_date <= end_date:
    date_str = current_date.strftime("%Y%m%d")
    url = f"https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?date={date_str}&json"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        day_data = response.json()
        filtered = [item for item in day_data if item.get("cc") in TARGET_CURRENCIES]
        all_records.extend(filtered)
    except Exception as e:
        print(f"Помилка за дату {date_str}: {e}")
    current_date += datetime.timedelta(days=3)

with open(JSON_FILE, "w", encoding="utf-8") as f:
    json.dump(all_records, f, ensure_ascii=False, indent=4)
print(f"Збережено {len(all_records)} записів у {JSON_FILE}")

with open(JSON_FILE, "r", encoding="utf-8") as f:
    json_data = json.load(f)

with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["exchangedate", "cc", "txt", "rate"])
    for row in json_data:
        writer.writerow([
            row.get("exchangedate"),
            row.get("cc"),
            row.get("txt"),
            row.get("rate")
        ])
print(f"2. Файл {JSON_FILE} прочитано та конвертовано у {CSV_FILE}")

s3_client = boto3.client("s3")
try:
    s3_client.upload_file(CSV_FILE, BUCKET_NAME, CSV_FILE)
    print(f"3. Успіх! Файл '{CSV_FILE}' вивантажено у бакет '{BUCKET_NAME}'.")
except ClientError as e:
    print(f"Помилка S3: {e}")
