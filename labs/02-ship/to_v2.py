from pathlib import Path

app = Path("main.py")
old = '''    return {"part": part, "in_stock": STOCK[part] > 0}
'''
new = '''    days = {"PW-100": 1, "PW-200": 1, "PW-400": 2}
    return {"part": part, "in_stock": STOCK[part] > 0, "arrives_in_days": days[part]}
'''
code = app.read_text()
assert code.count(old) == 1, "main.py is not version 1"
app.write_text(code.replace(old, new))
print("main.py is now version 2")
