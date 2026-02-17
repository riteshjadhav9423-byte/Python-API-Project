import pymongo
import json

client = pymongo.MongoClient("mongodb://localhost:27017/")
db = client["courses"]
collection = db["courses"]

with open("courses.json", "r") as f:
    courses = json.load(f)

collection.delete_many({})  # clear old data

for course in courses:
    collection.insert_one(course)

print("Data inserted successfully!")
client.close()
