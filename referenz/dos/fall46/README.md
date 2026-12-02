# Case 46 — Multiline code blocks

[Deutsch](README.de.md)

The program continues block parameters and expressions with a semicolon at the end of a line. It checks repeated evaluation of the same block, access to a captured variable, a nested block, and a block that continues to use local state after its creating function returns. All eight result lines, compiler diagnostics, and the exit status match CA-Clipper 5.3 Intl.

A comment after the semicolon preserves continuation. A blank or comment-only line without a semicolon ends it. An asterisk at the beginning of a continued line can be the multiplication operator. The Clipper documentation describes code blocks as expression lists. [CA-Clipper 5.3 manual](https://www.itlnet.net/programming/program/reference/c53g01c/ng418f5.html)

```sh
python3 referenz/programm.py fall46
python3 referenz/programm.py --dos fall46
```
