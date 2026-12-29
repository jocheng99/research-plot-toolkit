# Changelog

## 0.2.0

- Added single/double/custom physical size presets; choose actual journal
  dimensions independently.
- Added installed-font selection and approximate plain-text glyph coverage
  advice, shared linear color scales, common axis limits and a deduplicated legend.
- Added optional overwrite protection, staged multi-format export, batch export
  and JSON provenance (requested and best-effort observed output sizes, font policy,
  optional Poppler PDF font-embedding check).
  The existing save_figure overwrite default remains compatible.
- Added a three-figure synthetic gallery and opt-in outlined SVG glyphs.
- Extended CI to Windows and Ubuntu on Python 3.10/3.12, plus gallery and
  local regression checks.

- Documented source installation, API options and export limitations; added
  contribution instructions, package links and explicit dependencies.
- Added verification for nested styles, export validation before writes, and
  invalid command-line inputs.
- Invalid seed, DPI and repeated output formats now produce clear command-line
  usage errors before rendering. Figures are closed if export fails.
- Added a Windows GitHub Actions test job alongside the Linux jobs.

## 0.1.0

- Initial implementation of scoped publication styles, physical figure sizing,
  automatic panel labels and PNG/PDF/SVG export.
- Reproducible synthetic figure demo, small custom-line example, and unit tests.
