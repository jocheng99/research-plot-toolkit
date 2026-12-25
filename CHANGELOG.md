# Changelog

## Unreleased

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
