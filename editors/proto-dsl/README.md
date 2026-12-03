# Syntax highlighting for circuit files

TextMate grammars for the text form of `proto.lif.lang`, in the layout of a VS Code extension, which PyCharm (and
the other JetBrains IDEs) reads as a TextMate bundle:

| Grammar | Files | Highlights |
|---|---|---|
| `syntaxes/proto-net.tmLanguage.json` | `circuit.net` | `part`, `module`, `in`, `state` (one or several: `state a, b`), `register`, `input`, `bus` (and `relay`, its old name), `index`, `lesion`, `names`, `def`, `use "..." @ print`; the clauses `cleared by`, `until`, `reset`, `floor`, `while`, `as`; `<-` (write), `+=` (drive), `!`, `&`, `\|`, `[<k]`, `[>k]`, `[!=k]`; `any`, `atleast`, `slow`, `encode`, `decode`, `permute`, `unpermute`, `wta` (primitives, a colour of their own); the names each line defines; constants in capitals |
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

## The viewer's colours

The viewer's page colours the source files (its source card, `src/proto/viewers/motifs.html`) in five categories:
comments, keywords, the language's primitives (`any`, `slow`, `atleast`, `wta`, `encode`, `decode`, `permute`,
`unpermute`; scope `support.function.primitive.proto` here), strings, numbers. To have the page's own colours, set
these in the editor's TextMate colours (in PyCharm, Settings → Editor → Color Scheme → TextMate, where the primitives
take the colour of *support*/function entries; they apply only to files coloured by a TextMate bundle):

| Category | Light page | Dark page |
|---|---|---|
| Comment | `#6b6a64`, italic | `#9a998f`, italic |
| Keyword | `#2f5fd0`, bold | `#7ea2ff`, bold |
| Primitive (`any`, `wta`, ...) | `#9a3fb5`, bold | `#d08cf0`, bold |
| String | `#2e9d5b` | `#5cc98a` |
| Number | `#d9822b` | `#f0a050` |

In VS Code, the same in `settings.json`:

```json
"editor.tokenColorCustomizations": {
  "textMateRules": [
    { "scope": "comment.line.number-sign.proto", "settings": { "foreground": "#6b6a64", "fontStyle": "italic" } },
    { "scope": ["keyword.control.proto", "keyword.control.part.proto", "storage.type.proto"],
      "settings": { "foreground": "#2f5fd0", "fontStyle": "bold" } },
    { "scope": "support.function.primitive.proto", "settings": { "foreground": "#9a3fb5", "fontStyle": "bold" } },
    { "scope": "string.quoted.double.proto", "settings": { "foreground": "#2e9d5b" } },
    { "scope": "constant.numeric.proto", "settings": { "foreground": "#d9822b" } }
  ]
}
```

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
