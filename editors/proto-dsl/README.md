# Syntax highlighting for circuit files

TextMate grammars for the text form of `proto.lif.lang`, in the layout of a VS Code extension, which PyCharm (and
the other JetBrains IDEs) reads as a TextMate bundle:

| Grammar | Files | Highlights |
|---|---|---|
| `syntaxes/proto-net.tmLanguage.json` | `circuit.net` | `part`, `module`, `in`, `state` (one or several: `state a, b`), `register`, `input`, `bus` (and `relay`, its old name), `index`, `lesion`, `names`, `def`, `use "..." @ print`; the clauses `cleared by`, `until`, `reset`, `floor`, `while`, `as`; `<-` (write), `+=` (drive), `!`, `&`, `\|`, `[<k]`, `[>k]`, `[!=k]`; `any`, `atleast`, `slow`, `encode`, `decode`, `permute`, `unpermute`, `wta`; the names each line defines; constants in capitals |
| `syntaxes/proto-values.tmLanguage.json` | `circuit.consts`, `circuit.params` | `use "..." @ print`; `default KIND :`; roles at the start of a line, several on one line (`unit, link :`), indented under `in token:`; sets defined (`GATE = {...}`, over several lines too); keys (`w_relay:`, `w_set=`, `held=`, `rate=`, `drive=`); overrides `?NAME` |
| `syntaxes/proto-protocol.tmLanguage.json` | `circuit.protocol` | `experiment`, `conditions`, `seeds`, `measure`, `schedule`; `pulse ... for`, `wait`, `on`, `off`, a drive of its own (`at 30 mV`, `at 80 Hz`), `read ... [at onset of ...] over ... above ... as ... expect ... label`; `correct`, `wrong`, `time`, `draw`; `seed`, `condition`; Python's keywords |

The grammars match keywords by position (at the start of a statement), as `parse.py` and `protocol.py` do, so a
population named `floor` or `wait` elsewhere in an expression is not coloured as a keyword. When the language gains
a keyword, add it here too.

## PyCharm

1. Settings → Plugins: check that *TextMate Bundles* is enabled (it ships with PyCharm).
2. Settings → Editor → TextMate Bundles → `+` → choose this folder, `editors/proto-dsl`. Apply.
3. Reopen a `circuit.net`. If it still shows as plain text, the extension was claimed by another file type:
   Settings → Editor → File Types, find `*.net` (or `*.params`, `*.consts`, `*.protocol`) under *Text* or another
   type and remove it; PyCharm then gives the file to the bundle.

The colours come from the editor's scheme (Settings → Editor → Color Scheme → TextMate). Edits to the grammars are
read again when PyCharm restarts.

## VS Code

Copy or link this folder into the extensions folder (`%USERPROFILE%\.vscode\extensions\proto-dsl`), then reload
the window.

## GitHub

GitHub highlights with Linguist, which accepts a new language only once its extension appears in a few hundred
repositories, so these grammars cannot go there for now. `.gitattributes` at the root has GitHub show the four
files with Python's highlighting instead, which reads them well enough.

## Checking a change

`node` with `vscode-textmate` and `vscode-oniguruma` (the engine of VS Code) tokenizes a file with these grammars;
any TextMate playground does the same.
