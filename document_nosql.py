# ==========================================================
# CSV to MongoDB-style document database simulation - TAXI TRIP DATA
# ==========================================================

import csv
import json
from pathlib import Path


# Convert each flat CSV row into one document:
def convert_to_documents():
    documents = []
    with open('data2.csv', 'r', newline='') as file:
        data = csv.DictReader(file)
        for n, row in enumerate(data, start=1):
            documents.append({
                "_id": "T{:05d}".format(n),
                "passengerCount": row["passenger_count"],
                "vendorID": row["VendorID"],
                "journey": {
                    "pickupLocationID": int(row["PULocationID"]),
                    "dropoffLocationID": int(row["DOLocationID"]),
                    "pickupTime": row["tpep_pickup_datetime"],
                    "dropoffTime": row["tpep_dropoff_datetime"],
                    "tripDistance": float(row["trip_distance"]),
                    "storeAndForwardFlag": row["store_and_fwd_flag"],
                },
                "payment": {
                    "paymentType": row["payment_type"],
                    "rateCode": row["RatecodeID"],
                    "fareAmount": float(row["fare_amount"]),
                    "extra": float(row["extra"]),
                    "mtaTax": float(row["mta_tax"]),
                    "tipAmount": float(row["tip_amount"]),
                    "tollsAmount": float(row["tolls_amount"]),
                    "improvementSurcharge": float(row["improvement_surcharge"]),
                    "congestionSurcharge": float(row["congestion_surcharge"]),
                    "totalAmount": float(row["total_amount"]),
                },
            })
    return documents


class MockCollection:
    """Small in-memory simulation of selected MongoDB collection methods."""
    def __init__(self, documents=()):
        self.records = {}
        for document in documents:
            self.insert_one(document)

    def insert_one(self, document):
        key = document["_id"]
        if key in self.records:
            raise ValueError("Duplicate _id: " + str(key))
        self.records[key] = json.loads(json.dumps(document))

    def find_one(self, query):
        for document in self.records.values():
            if all(document.get(field) == value for field, value in query.items()):
                return json.loads(json.dumps(document))
        return None

    def find(self, query=None):
        query = query or {}
        return [json.loads(json.dumps(document)) for document in self.records.values()
                if all(document.get(field) == value for field, value in query.items())]

    def update_one(self, query, updates):
        if set(updates) != {"$set"}:
            raise ValueError("Only {$set: {...}} is supported in this simulation")
        for document in self.records.values():
            if all(document.get(field) == value for field, value in query.items()):
                for field, value in updates["$set"].items():
                    if field == "_id":
                        raise ValueError("Cannot modify _id")
                    document[field] = value
                return True
        return False


def show(document):
    if document is None:
        print("No matching trip found.")
    else:
        print(json.dumps(document, indent=4))


def save_documents():
    output = Path(__file__).resolve().parent / "Trip_Records.json" if "__file__" in globals() else Path.cwd() / "Trip_Records.json"
    output.write_text(json.dumps(db.trips.find(), indent=4), encoding="utf-8")
    print("Saved documents to:", output)


class MockDatabase:
    def __init__(self, documents):
        self.trips = MockCollection(documents)


db = MockDatabase(convert_to_documents())


def main():
    print("\nNYC TAXI - MongoDB DOCUMENT SIMULATION")
    print("Converted CSV rows into", len(db.trips.find()), "trip documents.")
    while True:
        print("\n1. Display trip documents") #Displays 
        print("2. Retrieve a trip by trip ID") #Displays one trip using find_one() on TripID
        print("3. Save documents as JSON") #Converts all trips into a .json file
        print("4. Update passenger count") #Updates the passenger count
        print("6. Exit")
        choice = input("Enter choice (1-3 or 6): ").strip()
        if choice == "1":
            for doc in db.trips.find():
                show(doc)
        elif choice == "2":
            trip_id = input("Enter trip ID (e.g., T00001): ").strip().upper()
            show(db.trips.find_one({"_id": trip_id}))
        elif choice == "3":
            save_documents()
        elif choice == "4":
            tripID = input("Enter TripID (e.g., T00001): ").strip().upper()
            passenger_count = input("Update passenger count: ").strip()
            if not passenger_count.isdigit():
                print("Invalid input.")
            elif db.trips.update_one({"_id": tripID}, {"$set": {"passengerCount": passenger_count}}):
               print("Updated document:")
               show(db.trips.find_one({"_id": tripID}))
            else:
               print("Order not found.")
        elif choice == "6":
            print("Exiting simulation.")
            break
        else:
            print("Invalid choice. Enter 1 through 6.")


if __name__ == "__main__":
    main()
