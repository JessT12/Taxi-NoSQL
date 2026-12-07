# ==========================================================
# NoSQL KEY-VALUE DATABASE - TAXI TRIP DATA
# JSON Document Representation
# ==========================================================
import csv, json

#Converts values from strings to floats and handles invalid or junk values in the dataset
def cleanup(value):
    try:
        return float(value)
    except (ValueError, TypeError):
        return 0.0 
    
#Create a dictionary to represent the key-value database
TaxiDB = {}

#Define a dictionary to map payment type codes to their descriptions
Payments = {
    "0": "Flex Fare trip",
    "1": "Credit card",
    "2": "Cash",
    "3": "No charge",
    "4": "Dispute",
    "5": "Unknown",
    "6": "Voided trip"
}


# ==========================================================
# Read the CSV file and populate the TaxiDB dictionary
# ==========================================================

with open('data.csv', 'r', newline='') as file:
    data = csv.DictReader(file)
    for row in data:
        key = row['payment_type'] #Identify the payment type to use as key

        #Create a new document for the payment type only if it has not been encountered yet
        if key not in TaxiDB:
            TaxiDB[key] = {
                "Payment_Method": Payments.get(key, "Missing"),
                "Total_Transactions": 0,
                "Total_Fare": 0,
                "Total_Tips": 0,
                "Total_Tolls": 0,
                "Total_Revenue": 0
            }

        #Get the document for the payment type and update its fields with the current row's data
        document = TaxiDB[key] 
        document["Total_Transactions"] += 1
        document["Total_Fare"] += cleanup(row['fare_amount'])
        document["Total_Tips"] += cleanup(row['tip_amount'])
        document["Total_Tolls"] += cleanup(row['tolls_amount'])
        document["Total_Revenue"] += cleanup(row['total_amount'])


#Round the total values to two decimal places for better readability
for document in TaxiDB.values():
    for field in ["Total_Fare", "Total_Tips", "Total_Tolls", "Total_Revenue"]:
        document[field] = round(document[field], 2)

#create json file
with open("key_value_output.json", "w") as file:
    json.dump(TaxiDB, file, indent=4)

print(json.dumps(TaxiDB, indent=4))


# ==========================================================
# Retrieve Revenue Information Using get()
# ==========================================================

print("===== CREDIT CARD =====")
credit = TaxiDB.get("1")
print(json.dumps(credit, indent=4))

print("===== CASH =====")
cash = TaxiDB.get("2")
print(json.dumps(cash, indent=4))

print("===== NO CHARGE =====")
no_charge = TaxiDB.get("3")
print(json.dumps(no_charge, indent=4))


# ==========================================================
# Update Revenue Information 
# ==========================================================

# Show the category before the update
print("===== BEFORE UPDATE =====")
print(json.dumps(TaxiDB.get("2"), indent=4))

# Define the new transaction
new_trip = {
    "payment_type": "2",
    "fare_amount": 20,
    "tip_amount": 3.50,
    "tolls_amount": 0,
    "total_amount": 23.50
}

#Get the category's document and add the new trip to it
document = TaxiDB.get(new_trip["payment_type"])
document["Total_Transactions"] += 1
document["Total_Fare"] = round(document["Total_Fare"] + new_trip["fare_amount"], 2)
document["Total_Tips"] = round(document["Total_Tips"] + new_trip["tip_amount"], 2)
document["Total_Tolls"] = round(document["Total_Tolls"] + new_trip["tolls_amount"], 2)
document["Total_Revenue"] = round(document["Total_Revenue"] + new_trip["total_amount"], 2)

#Show the category after the update
print("===== AFTER UPDATE =====")
print(json.dumps(TaxiDB.get("2"), indent=4))