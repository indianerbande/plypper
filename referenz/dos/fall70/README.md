# Case 70 — Financial functions

[Deutsch](README.de.md)

The case covers factorial, present value, future value, payment, interest, and number of periods. The tested financial functions in the original return zero at a zero interest rate. `PERIODS()` returns −1 when the payment is smaller than the interest charge.

A fresh DOS run uses CA-Clipper 5.3 Intl. and the locally patched CA-Clipper Tools 3.0b library.

```sh
python3 referenz/programm.py fall70
python3 referenz/programm.py --dos fall70
```
