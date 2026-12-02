# Case 41 — Tabs

[Deutsch](README.de.md)

`TABEXPAND()` pads up to the next tab stop. `TABPACK()` combines two or more padding bytes into a tab when the sequence ends exactly at a tab stop. Existing tabs and hard and soft line breaks recognized by Clipper Tools reset the column count. Padding bytes are preserved inside a section opened with a single or double quote. A line break ends the section.

The 58 output lines are compared as hexadecimal values so null bytes, extended DOS control characters, and spaces remain visible. The recording uses CA-Clipper Tools 3.0 US/Canada. [Historical TABEXPAND manual](https://harbour.github.io/ng/tools1-3/ng5c415.html) · [Historical TABPACK manual](https://harbour.github.io/ng/tools1-3/ng5ca4e.html)

```sh
python referenz/programm.py --dos fall41
```
