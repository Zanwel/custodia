"""Extrae el bloque bash del apartado N de quickstart.md y lo escribe en stdout."""
import re, sys
text = open(sys.argv[1], encoding="utf-8").read()
n = sys.argv[2]
sec = re.search(rf"^## {n}\. .*?(?=^## |\Z)", text, re.M | re.S).group(0)
blocks = re.findall(r"^```bash\n(.*?)^```", sec, re.M | re.S)
print("\n".join(blocks))
