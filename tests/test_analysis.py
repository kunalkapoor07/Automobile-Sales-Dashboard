import pathlib,tempfile,unittest
from datetime import datetime
from openpyxl import Workbook
from analyze import analyze
class Tests(unittest.TestCase):
    def test_sales(self):
        w=Workbook(); s=w.active;s.title='Automobile'
        s.append(['Make','CountryName','InvoiceDate','SalePrice','CostPrice','TotalDiscount','VehicleType'])
        s.append(['A','IN',datetime(2024,1,1),100,60,5,'Car'])
        s.append(['B','IN',datetime(2024,2,1),200,150,0,'Car'])
        s.append(['B','IN',None,100,60,0,'Car'])
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/'test.xlsx';w.save(p)
            r=analyze(p)
            self.assertEqual(r['summary']['records'],2)
            self.assertEqual(r['summary']['sale_minus_cost'],90)
            self.assertEqual(r['skipped'],1)
            self.assertEqual(len(r['breakdowns']['month']),2)
if __name__=='__main__': unittest.main()
