import json

def main():
    input_file = "logistics_ps.json"   # your existing JSON file
    output_file = "logistics_ps_fixed.json"  # new file with fixes

    with open(input_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Loop through each record and fix null or empty Module
    for entry in data:
        if not entry.get("Module"):  # catches None, null, and ""
            entry["Module"] = "PS"

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

    print(f"Updated file saved to {output_file}")

if __name__ == "__main__":
    main()
