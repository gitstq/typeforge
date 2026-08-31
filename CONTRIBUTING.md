# Contributing to TypeForge / 贡献指南

感谢你愿意参与 **TypeForge**！本项目坚持「零运行时依赖」的底线，欢迎提交 Issue、Pull Request、文档改进与使用案例。
Thank you for your interest in **TypeForge**. The project keeps a strict **zero-runtime-dependency** policy — issues, pull requests, docs and case studies are all welcome.

---

## 🌿 Development Setup / 开发准备

```bash
git clone https://github.com/gitstq/typeforge.git
cd typeforge
python3 -m venv .venv && source .venv/bin/activate   # optional / 可选
pip install -e .                                      # editable install / 可编辑安装
python -m unittest discover -s tests -t .                  # run tests / 运行测试
```

- Python 3.8+；**不要**在 `src/typeforge` 内引入任何第三方运行时依赖。
- Python 3.8+; **never** add third-party runtime dependencies under `src/typeforge`.

## ✅ Pull Request Checklist / PR 检查清单

1. 从最新 `main` 切出分支，命名建议 `feat/xxx`、`fix/xxx`、`docs/xxx`。
   Branch from the latest `main` (`feat/xxx`, `fix/xxx`, `docs/xxx`).
2. 新行为必须附带 `tests/` 单元测试，且全部通过（84+ tests green）。
   New behaviour ships with `tests/` coverage; keep the whole suite green.
3. 公开 API 变更需同步更新**三份 README**（简中 / 繁中 / English）与示例。
   Public API changes require updates in **all three READMEs** and examples.
4. 运行 `python -m compileall src tests` 与完整测试后再推送。
   Run `compileall` and the full suite before pushing.

## 📝 Commit Convention / 提交规范

遵循 Angular Conventional Commits：

| Prefix | 用途 / Purpose |
| --- | --- |
| `feat` | 新功能 / a new feature |
| `fix` | 缺陷修复 / a bug fix |
| `docs` | 仅文档 / documentation only |
| `test` | 仅测试 / tests only |
| `refactor` | 不改变外部行为的重构 / internal refactor |
| `perf` | 性能优化 / performance work |
| `chore` | 构建、工程化 / tooling & maintenance |

示例 / Example: `feat: add ULID string format`

## 🐞 Reporting Bugs / 缺陷反馈

请提供 / please include:

- 最小复现脚本 / minimal reproducer
- Python 版本与操作系统 / Python version and OS
- 实际输出与预期输出 / actual vs expected output
- 若方便，附上 `TypeForgeError.to_list()` 的结构化结果 / structured issues if possible

## 💡 Proposing Features / 功能建议

先开 Issue 描述使用场景与期望 API，再动手实现，避免重复劳动。
Open an issue describing the use case and proposed API before implementing.

## 🔒 Security / 安全问题

请勿在公开 Issue 披露漏洞；通过 GitHub 仓库的 **Security → Report a vulnerability** 私下联系维护者。
Do not file public issues for vulnerabilities; use **Security → Report a vulnerability**.

## 📄 License / 协议

提交即表示你同意你的贡献以 MIT License 授权。
By contributing, you agree your contribution is licensed under the MIT License.
