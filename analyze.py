"""Read the checked-in automobile workbook and generate aggregated SQL KPIs."""
import argparse
import json
import math
import sqlite3
from datetime import datetime
from pathlib import Path
from openpyxl import load_workbook

DEFAULT=Path(__file__).parent/'Automobile _Project_Dashboard_Datasets (1).xlsx'
FIELDS=('Make','CountryName','InvoiceDate','SalePrice','CostPrice','TotalDiscount','VehicleType')

def financial(value):
    try:
        val=float(value)
        return val if math.isfinite(val) and val>=0 else None
    except (TypeError,ValueError):
        return None

def analyze(path=DEFAULT):
    wb=load_workbook(path,read_only=True,data_only=True)
    try:
        rows=wb['Automobile'].iter_rows(values_only=True)
        header=next(rows)
        indices={field:header.index(field) for field in FIELDS}
        with sqlite3.connect(':memory:') as db:
            db.row_factory=sqlite3.Row
            db.execute('CREATE TABLE sales (make TEXT, country TEXT, month TEXT, sale REAL, cost REAL, discount REAL, vehicle TEXT)')
            skipped=0
            for row in rows:
                r={k:row[i] for k,i in indices.items()}
                values=[financial(r[k]) for k in ('SalePrice','CostPrice','TotalDiscount')]
                if not isinstance(r['InvoiceDate'],datetime) or any(v is None for v in values) or not r['Make'] or not r['CountryName']:
                    skipped+=1;continue
                db.execute('INSERT INTO sales VALUES(?,?,?,?,?,?,?)',(str(r['Make']),str(r['CountryName']),r['InvoiceDate'].strftime('%Y-%m'),*values,str(r['VehicleType'] or 'Unknown')))
            measures='COUNT(*) AS records, SUM(sale) AS recorded_sale_price, SUM(discount) AS recorded_discount, SUM(cost) AS recorded_cost, SUM(sale-cost) AS sale_minus_cost'
            summary=dict(db.execute('SELECT '+measures+' FROM sales').fetchone())
            groups={}
            for field in ('make','country','month','vehicle'):
                groups[field]=[dict(x) for x in db.execute('SELECT '+field+', '+measures+' FROM sales GROUP BY '+field+' ORDER BY '+('month' if field=='month' else 'recorded_sale_price DESC'))]
            return {'summary':summary,'skipped':skipped,'breakdowns':groups}
    finally: wb.close()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,default=DEFAULT)
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    result=json.dumps(analyze(a.input),indent=2,allow_nan=False)
    if a.output:a.output.write_text(result+'\n',encoding='utf-8')
    else:print(result)
