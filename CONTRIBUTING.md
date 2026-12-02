# Contributing to Plypper

[Deutsch](CONTRIBUTING.de.md)

A small PRG that behaves differently in Plypper and the original is already a useful contribution. You can also add a how-to, clarify a reference entry, or implement another form of a command. [Open an issue](https://github.com/indianerbande/plypper/issues/new/choose) · [Documentation](docs/README.md)

## Report a compatibility gap

- Include the Plypper version or commit, operating system, Python version, and Clipper or library version where relevant.
- Share the smallest PRG you wrote that reproduces the difference. For database issues, include a small synthetic DBF and the steps to create it.
- Show the expected and observed behavior. If you compared it with DOS, include the version you used and its output.
- A source citation is enough for original programs, manuals, and installation media. Publish files you have permission to share.

## Update code and documentation together

When you implement or change a command, function, or syntax variant, update the corresponding [reference](docs/README.md) in both English and German in the same pull request. Describe the supported syntax, parameters, return values, and visible limitations. Link a reference case or runnable example that exercises the new behavior. Update both versions of the relevant [how-to](README.md#reference-and-how-tos) if its procedure changes, or add a new how-to if it would help.

Use the unsuffixed Markdown file name for English, put the German version alongside it as `.de.md`, and link the two pages.

Write explanations and examples specifically for Plypper. Save PRG files in CP437 and Markdown in UTF-8. If you have only verified that an example compiles, say so. For claims about DOS compatibility, state what you compared and which version of the original you used.

## Verify changes locally

Run the checks from the repository root with Python 3.10 or later.

```sh
python -m unittest discover -s tests -v
python referenz/plattform.py
```

The optional packaging test uses PyInstaller. The portable reference tests use recorded DOS results. To run a single case, use a command such as `python referenz/programm.py fall99`. In case 56, the host file system may return a different order from DOS. Fresh comparisons use the original tools in your local installation. [DOS tests and setup](referenz/dos/README.md) · [Tools file search](docs/referenz/clipper-tools.md#files-and-directories)

Build and run modified examples through the entry point described in the how-to. For IDE changes, see the build steps in the [README](README.md#desktop-ide).

## Open a pull request

Describe the change and the variants you tested. Include known differences and the test commands you ran. A wheel and a Windows installer can be built from the verified checkout. [Installation and packaging](README.md#install-and-use-the-toolchain)
