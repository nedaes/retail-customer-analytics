import unittest
import pandas as pd
from analysis import clean, rfm, retention
class RetailTests(unittest.TestCase):
    def setUp(self):
        self.data=pd.read_csv("data/demo.csv")
    def test_clean(self):
        d,c=clean(self.data)
        self.assertTrue(d.Quantity.gt(0).all())
        self.assertTrue(d.UnitPrice.gt(0).all())
        self.assertTrue(d.CustomerId.notna().all())
        self.assertFalse(d.InvoiceNumber.str.startswith("C").any())
        self.assertTrue(0<=c<=1)
    def test_segments(self):
        d,_=clean(self.data)
        s=rfm(d)
        self.assertEqual(len(s),d.CustomerId.nunique())
        self.assertTrue(s.Recency.ge(1).all())
    def test_retention(self):
        d,_=clean(self.data)
        c=retention(d)
        self.assertTrue(c[1].eq(100).all())
        self.assertTrue(c.stack().between(0,100).all())
if __name__=="__main__":unittest.main()
