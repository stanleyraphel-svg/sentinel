## Day 1
- Day 0's .gitignore was missing data/ and *.duckdb; replaced it with v2's 10 lines so generated data never reaches Git.
- Pasted Makefile indents can turn into spaces; `cat -A Makefile` shows real tabs as ^I.

## Day 2
- VS Code reopened with the Jupyter and Python extensions disabled; re-enabled them and re-picked the .venv kernel.
- money.py gate matched exactly: 12000 360 0.351 / 0.0758 1019 32 50132.

## Day 3
- cli.py accidentally got write.py's code, so `make data` exited in a second with no output and no data/raw; `head -1` on each file found it.
- make data takes ~90 s at SF 0.2 on my laptop (Guidebook: ~8 s); make test = 7 passed in 47 s.