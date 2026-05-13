# ICS0019 Homework Projects

Course assignments collected in one repository. Each subdirectory is a standalone project.

---

## Projects

### [string_reverser/](string_reverser/)

A minimal Python package that reverses strings, published to Test PyPI.

**Install**
```bash
pip install -i https://test.pypi.org/simple/ string-reverser-mvoitk==0.1.0
```

**Usage**
```python
from string_reverser import reverse_string

print(reverse_string("hello"))  # olleh
```

---

### [string_reverser_web/](string_reverser_web/)

Flask web app with a form UI that uses the `string_reverser` package.

**Run**
```bash
pip install flask
pip install -i https://test.pypi.org/simple/ string-reverser-mvoitk==0.1.0
python3 string_reverser_web/app.py
```

Open http://127.0.0.1:5000

---

### [ics0019web/](ics0019web/) and [ics0019web 2/](ics0019web%202/)

Flask REST API for managing cafes. Data is loaded from `cafes.csv`.

**Endpoints**

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/kohvikud` | List all cafes |
| GET | `/api/kohvikud/open?from=HH:MM&to=HH:MM` | Filter cafes open during a time interval |
| POST | `/api/kohvikud` | Add a cafe |
| PUT | `/api/kohvikud/<id>` | Update a cafe |
| DELETE | `/api/kohvikud/<id>` | Delete a cafe |

**Run**
```bash
pip install flask
python3 ics0019web/app.py
```

---

### [webspider/](webspider/)

Web scraper that pulls product listings from euronics.ee and stores them in SQLite. Includes a Flask UI to trigger scrapes and filter results by price.

**Categories:** appliances, TVs, smartphones

**Run**
```bash
pip install flask requests beautifulsoup4
python3 webspider/app.py
```

Open http://127.0.0.1:5001

**API**

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/products?min_price=N` | Products above a price threshold |
| POST | `/api/scrape` | Start a scrape job |

---

### [PythonProject/](PythonProject/)

Script that visualizes direct flights from Tallinn (TLL) in 2020 vs 2026 on a map using Cartopy and Matplotlib. Saves the result as `lennud.png`.

**Run**
```bash
pip install pandas matplotlib cartopy
python3 PythonProject/lennud.py
python3 PythonProject/lennud.py --name "Your Name"
```
