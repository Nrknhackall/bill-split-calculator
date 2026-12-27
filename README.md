# Bill Split Calculator

Calculate subtotal, tax, and tip with `Decimal` arithmetic, then split the total into cent-accurate shares. When the total does not divide evenly, remaining cents go to the first people in order. Tax and tip percentages are each applied to the subtotal.

```powershell
python bill_split_calculator.py 48.50 3 --tax-rate 8.25 --tip-rate 18
```

Requires Python 3.10+ and the standard library only. Amounts and rates are non-negative decimal values. Exit status is 0 on success and 2 for invalid input, including amounts beyond the supported decimal precision.

Run tests with `python -m unittest discover -s tests -v`.
