import csv, json

#converts values from strings to floats and handles invalid or junk values in the dataset
def cleanup(value):
    try:
        return float(value)
    except (ValueError, TypeError):
        return 0.0 

TaxiDB = {}

Payments = {
    "0": "Flex Fare trip",
    "1": "Credit card",
    "2": "Cash",
    "3": "No charge",
    "4": "Dispute",
    "5": "Unknown",
    "6": "Voided trip"
}

with open('data.csv', 'r', newline='') as file:
    data = csv.DictReader(file)
    for row in data:
        key = row['payment_type']
        
        if key not in TaxiDB:
            TaxiDB[key] = {
                "Payment_Method": Payments.get(key, "Missing"),
                "Total_Transactions": 0,
                "Total_Fare": 0,
                "Total_Tips": 0,
                "Total_Tolls": 0,
                "Total_Revenue": 0
            }

        document = TaxiDB[key]
        
        document["Total_Transactions"] += 1
        document["Total_Fare"] += cleanup(row['fare_amount'])
        document["Total_Tips"] += cleanup(row['tip_amount'])
        document["Total_Tolls"] += cleanup(row['tolls_amount'])
        document["Total_Revenue"] += cleanup(row['total_amount'])

for document in TaxiDB.values():
    for field in ["Total_Fare", "Total_Tips", "Total_Tolls", "Total_Revenue"]:
        document[field] = round(document[field], 2)

print(json.dumps(TaxiDB, indent=4))