import csv

partitions = {}

with open('data.csv', 'r', newline='') as file:
    data = csv.DictReader(file)
    tripID = 0

    for row in data:
        vendor = row['VendorID']
        tripMonth = row['tpep_pickup_datetime'][:7] #extract the year and month from the timestamp
        tripDay = row['tpep_pickup_datetime'][8:10] #extract the date from the timestamp
        tripTime = row['tpep_pickup_datetime'][11:19] #extract the day andtime from the timestamp
        tripID += 1
        key = f"{vendor}_{tripMonth}" #create each row's key

        if key not in partitions:
            partitions[key] = []
        
        partitions[key].append({
            "trip_id": tripID,
            "trip_day": tripDay,
            "trip_time": tripTime,
            "passenger_count": row['passenger_count'],
            "trip_distance": row['trip_distance'],
            "payment_type": row['payment_type'],
            "fare_amount": row['fare_amount'],
            "tip_amount": row['tip_amount'],
            "tolls_amount": row['tolls_amount'],
            "total_amount": row['total_amount']
        })

for p in partitions:
    partitions[p].sort(key=lambda t: (t["trip_day"], t["trip_time"], t["trip_id"]))

p1 = partitions["1_2020-01"]

print("Partition 1_2020-01")
print("trip_day  trip_time  trip_id")
for t in p1[:40]:
    print(t["trip_day"], "   ", t["trip_time"], "  ", t["trip_id"])


p2 = partitions["2_2020-01"]

print("Partition 2_2020-01")
print("trip_day  trip_time  trip_id")
for t in p2[:40]:
    print(t["trip_day"], "   ", t["trip_time"], "  ", t["trip_id"])