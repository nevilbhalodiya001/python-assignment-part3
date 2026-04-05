import requests
from datetime import datetime


print("\n--- task 1: file stuff ---\n")

# writing notes to file
lines = [
    "Topic 1: Variables store data. Python is dynamically typed.\n",
    "Topic 2: Lists are ordered and mutable.\n",
    "Topic 3: Dictionaries store key-value pairs.\n",
    "Topic 4: Loops automate repetitive tasks.\n",
    "Topic 5: Exception handling prevents crashes.\n",
]

with open("python_notes.txt", "w", encoding="utf-8") as f:
    f.writelines(lines)
print("file written successfully.")

# appending 2 more lines
with open("python_notes.txt", "a", encoding="utf-8") as f:
    f.write("Topic 6: Functions help us reuse code easily.\n")
    f.write("Topic 7: The requests library helps with API calls.\n")
print("lines appended.")

# reading file back
print("\nfile contents:")
with open("python_notes.txt", "r", encoding="utf-8") as f:
    all_lines = f.readlines()

for i, line in enumerate(all_lines, 1):
    print(str(i) + ". " + line.strip())

print("\ntotal lines:", len(all_lines))

# keyword search
kw = input("\nenter keyword to search: ")
found = False
for line in all_lines:
    if kw.lower() in line.lower():
        print(" ->", line.strip())
        found = True
if not found:
    print("no lines found with that keyword")


# ---- helper: log errors to file ----

def log_error(where, etype, msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = "[" + ts + "] ERROR in " + where + ": " + etype + " — " + msg + "\n"
    with open("error_log.txt", "a", encoding="utf-8") as f:
        f.write(entry)


print("\n--- task 2: api calls ---\n")

url = "https://dummyjson.com/products"

# fetch 20 products
print("fetching 20 products...\n")
try:
    res = requests.get(url + "?limit=20", timeout=5)
    data = res.json()
    prods = data["products"]

    print(f"{'ID':<4}| {'Title':<32}| {'Category':<14}| {'Price':<9}| Rating")
    print("-" * 70)
    for p in prods:
        print(f"{p['id']:<4}| {p['title']:<32}| {p['category']:<14}| ${p['price']:<8}| {p['rating']}")

except requests.exceptions.ConnectionError:
    print("connection failed. check internet.")
    log_error("fetch_products", "ConnectionError", "could not connect")
except requests.exceptions.Timeout:
    print("request timed out.")
    log_error("fetch_products", "Timeout", "request timed out")
except Exception as e:
    print("unexpected error:", e)
    log_error("fetch_products", "Exception", str(e))

# filter rating >= 4.5 and sort by price desc
print("\n--- rating >= 4.5 sorted by price ---\n")
try:
    good = [p for p in prods if p["rating"] >= 4.5]
    good.sort(key=lambda x: x["price"], reverse=True)
    for p in good:
        print(p["title"], "| $"+str(p["price"]), "| rating:", p["rating"])
except Exception as e:
    print("error:", e)

# laptops category
print("\n--- laptops ---\n")
try:
    res = requests.get(url + "/category/laptops", timeout=5)
    ldata = res.json()
    for lap in ldata["products"]:
        print(lap["title"], "-", "$"+str(lap["price"]))

except requests.exceptions.ConnectionError:
    print("connection failed.")
    log_error("fetch_laptops", "ConnectionError", "could not connect")
except requests.exceptions.Timeout:
    print("timed out.")
    log_error("fetch_laptops", "Timeout", "timed out fetching laptops")
except Exception as e:
    print("error:", e)
    log_error("fetch_laptops", "Exception", str(e))

# post request
print("\n--- post: add product ---\n")
new_p = {
    "title": "My Custom Product",
    "price": 999,
    "category": "electronics",
    "description": "A product I created via API"
}
try:
    res = requests.post(url + "/add", json=new_p, timeout=5)
    print("response:", res.json())

except requests.exceptions.ConnectionError:
    print("connection failed.")
    log_error("post_product", "ConnectionError", "could not connect")
except requests.exceptions.Timeout:
    print("timed out.")
    log_error("post_product", "Timeout", "post request timed out")
except Exception as e:
    print("error:", e)
    log_error("post_product", "Exception", str(e))


print("\n--- task 3: exception handling ---\n")

# part a - safe divide
def safe_divide(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        return "Error: Cannot divide by zero"
    except TypeError:
        return "Error: Invalid input types"

print("10/2 =", safe_divide(10, 2))
print("10/0 =", safe_divide(10, 0))
print("ten/2 =", safe_divide("ten", 2))

# part b - safe file reader
def read_file_safe(fname):
    try:
        with open(fname, "r", encoding="utf-8") as f:
            content = f.read()
        return content
    except FileNotFoundError:
        print("Error: File '" + fname + "' not found.")
    finally:
        print("File operation attempt complete.")

print("\nreading python_notes.txt:")
c = read_file_safe("python_notes.txt")
if c:
    print(c[:80], "...")

print("\nreading ghost_file.txt:")
read_file_safe("ghost_file.txt")

# part d - input loop for product lookup
print("\n--- product lookup ---\n")
while True:
    uid = input("Enter product ID (1-100) or 'quit': ")

    if uid.lower() == "quit":
        print("bye!")
        break

    if not uid.isdigit():
        print("please enter a number")
        continue

    pid = int(uid)
    if pid < 1 or pid > 100:
        print("must be between 1 and 100")
        continue

    try:
        res = requests.get(url + "/" + str(pid), timeout=5)
        if res.status_code == 404:
            print("product not found.")
            log_error("lookup_product", "HTTPError", "404 for product id " + str(pid))
        elif res.status_code == 200:
            p = res.json()
            print("Title:", p["title"])
            print("Price: $"+str(p["price"]))
        else:
            print("got status:", res.status_code)

    except requests.exceptions.ConnectionError:
        print("connection failed.")
        log_error("lookup_product", "ConnectionError", "could not reach api")
    except requests.exceptions.Timeout:
        print("timed out.")
        log_error("lookup_product", "Timeout", "timed out for id " + str(pid))
    except Exception as e:
        print("error:", e)
        log_error("lookup_product", "Exception", str(e))


print("\n--- task 4: logging ---\n")

# trigger 1 - fake url to cause connection error
print("trying fake url...")
try:
    res = requests.get("https://this-host-does-not-exist-xyz.com/api", timeout=5)
except requests.exceptions.ConnectionError:
    print("connection failed as expected")
    log_error("fetch_products", "ConnectionError", "No connection could be made to fake URL")
except requests.exceptions.Timeout:
    print("timed out")
    log_error("fetch_products", "Timeout", "fake url timed out")
except Exception as e:
    log_error("fetch_products", "Exception", str(e))

# trigger 2 - product id 999 to get 404
print("trying product id 999...")
try:
    res = requests.get(url + "/999", timeout=5)
    if res.status_code != 200:
        print("got", res.status_code, "for id 999")
        log_error("lookup_product", "HTTPError", "404 Not Found for product ID 999")
except requests.exceptions.ConnectionError:
    print("connection failed.")
    log_error("lookup_product", "ConnectionError", "could not reach api")
except Exception as e:
    log_error("lookup_product", "Exception", str(e))

# print the error log
print("\n--- error_log.txt ---\n")
with open("error_log.txt", "r", encoding="utf-8") as f:
    print(f.read())
