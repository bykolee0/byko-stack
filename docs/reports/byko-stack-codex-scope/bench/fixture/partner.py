def encode(row):
    return {"number": row["number"], "wait": row.get("wait")}
