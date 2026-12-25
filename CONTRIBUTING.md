# Contributing

This project is a small plotting utility. Keep changes focused on figure
styling, layout, export, documentation and reproducibility. Please do not add
domain-specific analyses or private measurement datasets.

## Local development

From a cloned repository root, use Python 3.10+ and a virtual environment
(see the [installation instructions](README.md#quick-start)):

```bash
python -m pip install -e ".[test]"
python -m unittest discover -s tests -v
research-plot-demo --out outputs --seed 42
python examples/custom_line.py
```

Use the headless `Agg` backend on servers. On Windows PowerShell, set it with
`$env:MPLBACKEND = "Agg"`; on Linux/macOS, `export MPLBACKEND=Agg`.

## Reporting and fixing bugs

- Include the toolkit, Python, NumPy and Matplotlib versions, operating system,
  the command or function call, and the observed behavior.
- Reproduce a plotting issue with minimal synthetic data. Do not upload private
  data, credentials, or unpublished figures.
- Add a focused regression test for behavioral fixes. Verify physical figure
  size and file formats where relevant. Generated output under `outputs/`
  is ignored; include a static synthetic example only when necessary.
- Record user-facing changes in the Unreleased section of the changelog.

中文：请用最小可复现的合成数据提交问题，说明运行版本与操作系统；不要上传私人数据、
密钥或未公开图表。功能修改应附测试及简短变更记录。
