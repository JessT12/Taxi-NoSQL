
"""NYC Taxi Revenue: CSV to MongoDB-style document database simulation"""
import csv
import json
from pathlib import Path

CSV_NAME = "taxi_trips.csv"   #Name of CSV file

BASE = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
CSV_FILE = BASE / CSV_NAME


# Convert each flat CSV row into one document:
def convert_to_documents():
    documents = []
    with open(CSV_FILE, newline="", encoding="utf-8-sig") as f:
        for n, row in enumerate(csv.DictReader(f), start=1):
            documents.append({
                "_id": "T{:05d}".format(n),
                "passengerCount": int(row["passenger_count"]),
                "vendorID": int(row["VendorID"]),
                "journey": {
                    "pickupLocationID": int(row["PULocationID"]),
                    "dropoffLocationID": int(row["DOLocationID"]),
                    "pickupTime": (row["tpep_pickup_datetime"]),
                    "dropoffTime": (row["tpep_dropoff_datetime"]),
                    "tripDistance": float(row["trip_distance"]),
                    "storeAndForwardFlag": row["store_and_fwd_flag"],
                },
                "payment": {
                    "paymentType": int(row["payment_type"]),
                    "rateCode": int(row["RatecodeID"]),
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
        # Simplified MongoDB $set support for top-level fields only.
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
        print("\n1. Display trip documents")
        print("2. Retrieve a trip by trip ID")
        print("3. Retrieve trips by vendor ID")
        print("4. Update passenger count")
        print("5. Save documents as JSON")
        print("6. Exit")
        choice = input("Enter choice (1-6): ").strip()
        if choice == "1":
            count = input("How many trips to display? (Enter for 5): ").strip()
            for doc in db.trips.find()[:int(count) if count else 5]:
                show(doc)
        elif choice == "2":
            trip_id = input("Enter trip ID (e.g., T00001): ").strip().upper()
            show(db.trips.find_one({"_id": trip_id}))
        elif choice == "3":
            vendor = input("Enter vendor ID (1 or 2): ").strip()
            if not vendor.isdigit():
                print("Vendor ID must be a number.")
                continue
            matches = db.trips.find({"vendorID": int(vendor)})
            print(len(matches), "matching trips found.")
            for doc in matches[:5]:
                show(doc)
            if len(matches) > 5:
                print("... showing the first 5 only.")
        elif choice == "4":
            trip_id = input("Enter trip ID: ").strip().upper()
            count = input("New passenger count (1-6): ").strip()
            if not count.isdigit() or not 1 <= int(count) <= 6:
                print("Invalid passenger count.")
            elif db.trips.update_one({"_id": trip_id}, {"$set": {"passengerCount": int(count)}}):
                print("Updated document:")
                show(db.trips.find_one({"_id": trip_id}))
            else:
                print("Trip not found.")
        elif choice == "5":
            save_documents()
        elif choice == "6":
            print("Exiting simulation.")
            break
        else:
            print("Invalid choice. Enter 1 through 6.")


if __name__ == "__main__":
    main()
