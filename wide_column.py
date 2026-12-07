import csv

partitions = {}

with open('data2.csv', 'r', newline='') as file:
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


## Design B: Partition by Trip Date with Hash Bucketing ##
buckets = 4 #Number of buckets
partitionsB = {}

with open('data2.csv', 'r', newline='') as file:
    data = csv.DictReader(file)
    tripID = 0

    for row in data:
        tripDate = row['tpep_pickup_datetime'][:10] #extract the year, month, and day from the timestamp
        tripTime = row['tpep_pickup_datetime'][11:19] #extract the day andtime from the timestamp
        tripID += 1
        bucketID = tripID % buckets #Bucket hash function
        keyB = f"{tripDate}_{bucketID}" #Key of each row based on tripDay and its assigned BucketID

        if keyB not in partitionsB:
            partitionsB[keyB] = []
        
        partitionsB[keyB].append({
            "trip_id": tripID,
            "vendor": row['VendorID'],
            "trip_time": tripTime,
            "passenger_count": row['passenger_count'],
            "trip_distance": row['trip_distance'],
            "payment_type": row['payment_type'],
            "fare_amount": row['fare_amount'],
            "tip_amount": row['tip_amount'],
            "tolls_amount": row['tolls_amount'],
            "total_amount": row['total_amount']
        })


for p in partitionsB:
    partitionsB[p].sort(key=lambda t: (t["trip_id"]))


print("Bucket assignments for 2019-12-31")
print("bucket_id  partition_key     trip_count  first_trip_ids")

total = 0
for b in range(buckets):
    k = f"{'2019-12-31'}_{b}"
    rows = partitionsB.get(k, [])
    total += len(rows)
    sample_ids = [r["trip_id"] for r in rows[:5]]
    print(f"{b:<10} {k:<17} {len(rows):<11} {sample_ids}")

print("Total trips across buckets:", total)


day_records = []
for b in range(buckets):
    day_records.extend(partitionsB.get(f"{'2019-12-31'}_{b}", []))

# merge into one ordered result (by time, then trip_id)
day_records.sort(key=lambda t: (t["trip_time"], t["trip_id"]))

print(f"Retrieved {len(day_records)} records for 2019-12-31")
for r in day_records[:10]:
    print(r["trip_id"], r["trip_time"], r["fare_amount"], r["total_amount"])