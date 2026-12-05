# Naming experiments, their steps and their circuits

Status: scheme A approved (2026-12-04), with the header as below; migration in progress.

## What there is now

- Python experiments: `experiments/lif/<family>/lNN_lif_<slug>.py`, docs `docs/experiments/lif/<family>/lNN_lif_<slug>.md`.
  The slug says what the experiment is; `lif` is redundant under `lif/`. Letters mark an experiment inserted in the
  sequence with its own doc and status line (L51b, L52b, L65a).
- Text experiments (`08_tokens`): a folder per circuit, named by id only (`l62/`, `l63/`, `l64/`, `l65/`, `l65a/`,
  `l66/`), and by id plus a word for what is not one experiment: a step (`l66_world/`, `l66_explore/`) or another
  writing of the same circuit (`l62_faithful/`). The doc keeps the slug (`l64_lif_bound_walk.md`), the folder does
  not, and `_word` means a step in one place and a variant in another.
- Ids (`L64`) are the address everything cites: about 2,300 mentions in the docs and README, the results files,
  Python imports by name (`import l45_lif_amplified_steps as l45`).
- `use "../l65" @ 7af16dbeae8e` finds a circuit by relative path; the print is of the compiled circuit, not of the
  path. The copies in `experiments/.pins/` record their folder in `.origin`. `proto.lif.lang.viewer.page.resolve` finds a
  folder by path, by folder name, or by a unique prefix.

## Scheme A (recommended): the id stays, the folder says what it is, steps are subfolders

One rule: **one experiment = one id = one folder = one doc = one status line**. Inside it, a path segment is an id
segment.

| What | Id | Folder | Doc |
|---|---|---|---|
| an experiment | `L64` | `08_tokens/l64_bound_walk/` | `l64_lif_bound_walk.md` (unchanged) |
| an inserted experiment | `L65a` | `08_tokens/l65a_four_relations/` | `l65a_lif_four_relations.md` |
| a step (ordered in time) | `L66.2` | `08_tokens/l66_closed_loop/2_world/` | a section of `l66_lif_closed_loop.md` |
| a variant (unordered: another writing, a circuit-level lesion) | `L62.faithful` | `08_tokens/l62_bound_links/faithful/` | a paragraph of `l62_lif_bound_links.md` |

- Steps are numbered (`1_wait/`, `2_world/`, `3_explore/`), variants are named: the digit tells which it is. An
  experiment with one circuit keeps `circuit.*` in its own folder; once it has a second step, step 1 moves into
  `1_<slug>/` (its id `L66` becomes `L66.1`, the old id kept as an alias).
- The folder's slug is the doc's slug without `lif_`.
- **A title in each circuit**: a directive on the `.net`'s first line,

      title "The moves carried out in the world, the place reached checked"

  The id is not written in the file: it comes from the path, so the two cannot drift. Tools show both
  (`L66.2 The moves carried out ...`): page, graph, view, the results header beside the fingerprint. The directive
  makes no population or projection, so fingerprints and shapes do not change.
- **A description**: the comment lines right after `title`, before the first statement, are the circuit's
  description, read by the tools as a docstring is (`ids.description_of`, shown under the title in the viewer).
  Kept as comments rather than a keyword: it is often several lines, easier to read and write after `#` than
  inside quotes.
- **`use` by id**: `use L65 @ 7af16dbeae8e` finds the folder through the index of ids, so a later move breaks no
  `use`; `use "../path"` still works.
- **Aliases**: `resolve` takes the id (`l66.2`, `L66.2`), the path, a word of the title or slug only one folder has
  (`world`), and the old folder names (`l66_world`, `l62_faithful`, ...) through a small table, so old commands and
  notes keep working. The `.origin` of the pinned copies is rewritten to the new paths.
- Python experiments stay as they are (older experiments are not rewritten); their files already carry a slug.
- A test checks every text folder: name matches the pattern, `.net` has a title, the doc exists, no two ids collide.

Migration, once approved and once the L66 work in progress is committed: `git mv` of the 9 folders (l62,
l62_faithful, l63, l64, l65, l65a, l66, l66_world, l66_explore); the `use` lines (6); the `.origin` files (12); the
test paths (about 5); the docs' path mentions (about 20, the ids themselves unchanged); `title` in the language and
the tools. Check: every circuit's fingerprint and shape unchanged (the language tests already compare them).

## Scheme B: folders by question, numbers out of the paths

`experiments/lif/08_tokens/closed_loop/world/`, `.../bound_links/faithful/`; the id written in the `.net`
(`id L66.2`, `title "..."`). Paths read as sentences, but listings lose the order of the work, the id lives apart from
the path and can drift or collide, the docs' 2,300 ids and the Python imports keep the numbers anyway, so the tree
and the text speak two languages. Worth it only if the numbering itself were to go, which nothing calls for.
