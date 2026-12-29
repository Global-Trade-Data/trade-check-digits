# trade-check-digits

Finds typing mistakes in the numbers on shipping documents. One Python file, no dependencies, works offline.

| Number | Standard | What is checked |
|---|---|---|
| Container number | ISO 6346 | shape, equipment category (U, J, Z) and check digit |
| Air waybill number | remainder after dividing the seven-digit serial by 7 | shape and check digit |
| Barcode: GTIN-8, 12, 13, 14 and SSCC | GS1 modulo 10 | length and check digit |

## Who it is for

People who receive container lists, air waybill lists or carton barcodes in spreadsheets and want to catch wrong numbers before a booking, a customs entry or a tracking request.

## Check a whole column

```
$ python trade_check_digits.py container --csv example.csv --column container_no
row,number,status,detail
2,CSQU3054383,ok,
3,CSQU3504383,wrong_check_digit,"expected 8, found 3; possible: CSQU3054383"
4,CSQU3O54383,wrong_format,possible: CSQU3054383
```

`row` is the row in the file, so you can go straight to it. The exit code is 1 if any number fails.

The "possible" numbers are valid numbers that differ by one swap of neighbouring characters or by a common mix-up (letter O and zero, I and 1, S and 5, B and 8). Compare them with a photo of the container door or with the original document. Do not correct a number automatically.

## Use it in code

```python
from trade_check_digits import is_valid, check, suggest

is_valid("container", "CSQU 305438-3")   # True
check("awb", "020-12345674")[0]          # 'wrong_check_digit'
suggest("container", "CSQU3504383")      # ['CSQU3054383']
```

## Limits

- A correct check digit does not prove that the container, shipment or product exists, or who owns it.
- ISO 6346 writes a remainder of 10 as 0, so a few errors in container numbers go unnoticed.
- The air waybill check misses some errors, for example a 0 typed as 7.
- Containers used only on North American railways may have no check digit.

If you need many other kinds of identifiers, [python-stdnum](https://pypi.org/project/python-stdnum/) covers a much longer list. This project adds the spreadsheet report and the list of likely typing mistakes.

## Sources

- [Bureau International des Containers: check digit calculator](https://www.bic-code.org/check-digit-calculator/)
- [GS1: how to calculate a check digit manually](https://www.gs1.org/services/how-calculate-check-digit-manually)

Last checked: 25 December 2026.

## Tests

`python -m unittest tests/test_check_digits.py`

## Licence

MIT. Maintained by TradeInt. A browser version of the container check, with the sum shown step by step, is on [tradeint.io](https://tradeint.io/tools/container-number-check/).
