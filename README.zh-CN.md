<div align="center">

<img src="assets/banner.zh-CN.svg" alt="SectionEchoLens · 跨角色提示词重复段落分组、实际冗余 token 统计" width="100%">

**按提示词角色检查重复，区分同角色冗余与跨角色复述。**

<img src="assets/badges.zh-CN.svg" alt="Python 3.11+，零运行依赖，版本 0.1.0，Ruff 0.17.8，0BSD" height="22">

[English](README.md) · **简体中文** · [持续集成](https://github.com/llwwx/SectionEchoLens/actions/workflows/ci.yml)

[快速开始](#快速开始) · [集成示例](#集成示例) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [开发验证](#开发验证)

</div>

**一分钟试跑** · Python 3.11+ · 在仓库根目录运行 · 只需标准库

同一要求在系统消息中出现一次，在开发者消息中出现两次。按角色检查时，只有第二条开发者消息计入重复词元。

```bash
python sectionecholens.py examples/roles.json --json
```

[输入](examples/roles.json) → [完整报告](examples/roles.report.json)，`REVIEW`，退出码 `1`。

报告中的 `summary`

```json
{
  "sections": 3,
  "duplicate_groups": 1,
  "unapproved_groups": 1,
  "redundant_known_tokens": 3,
  "redundant_unknown_counts": 0,
  "cross_role_texts": 1
}
```

## 哪些内容计入重复量？

设置 `scope: "role"` 后按归一化文本和角色共同分组。每个角色内首次出现的内容作为基准。除非组内所有片段都标记了 `reusable: true`，后续出现的内容会按用户提供的词元数计入重复量。缺少词元数的记录单独统计。示例中按角色计 3 个已知词元，按整份提示词计 7 个。

`details.cross_role` 列出跨角色文本的摘要及角色。按角色检查时，仅有这类记录不会触发复核。省略该字段或使用 `"prompt"` 可跨角色比较。两种模式都不会在报告中写入正文或改动提示词，删除前仍需核对语义。

## 为什么用 SectionEchoLens

- 系统文本在用户轮次重复。
- 空白差异掩盖重复。
- 重复段落未获复用标记。

<img src="assets/concept.zh-CN.svg" alt="通过与复核样例的字段对照 · duplicate_groups" width="100%">

## 快速开始

在仓库根目录使用 **Python 3.11 或更高版本** 即可运行，只需标准库。

```bash
python sectionecholens.py examples/clean.json
python -m pip install .
sectionecholens examples/clean.json --json
```

下一条命令预期返回退出码 1。查看报告即可定位触发复核的原因。

```bash
sectionecholens examples/flagged.json
```

<img src="assets/demo.zh-CN.svg" alt="SectionEchoLens 两组示例的终端输出及退出码 0 和 1" width="100%">

## 工作原理

先做 Unicode NFC 规范化并合并连续空白，保留大小写，再按完整文本是否相同分组。比较角色内和跨角色的重复位置，使用调用方提供的词元数统计冗余。

## 集成示例

### 只改一处，验证判定边界

在内存中修改通过检查的样例，观察判定如何改变。原文件保持不变。

```python
import json
from pathlib import Path
from sectionecholens import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["sections"][1]["text"] = "Use structured output"
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

预期摘要

```json
{
  "sections": 2,
  "duplicate_groups": 1,
  "unapproved_groups": 1,
  "redundant_known_tokens": 4,
  "redundant_unknown_counts": 0
}
```

### 持续集成检查

安装后可在流水线中运行通过样例并保存 JSON 报告。将输入路径换成自己的文件即可执行相同检查。

```bash
sectionecholens examples/clean.json --json > report.json
```

## 输入与输出

`sections` 按顺序给出唯一 `id`、`text` 和 `role`。角色可选 `system`、`developer`、`user` 或 `assistant`。可选字段 `tokens` 为外部测得的词元数，`reusable` 为布尔值。若某组有意重复，组内每一项都需标记为可复用。

下表列出 [clean.json](examples/clean.json) 和 [flagged.json](examples/flagged.json) 的字段。括号内为集合大小，横线表示该样例未提供此字段。

| 输入字段 | clean | flagged |
| --- | --- | --- |
| `sections` | 数组 (2) | 数组 (2) |

报告包含版本 `schema_version`、布尔判定 `ok`、摘要 `summary` 和明细 `details`。以下为两份样例的实测摘要。

| 摘要字段 | clean | flagged |
| --- | --- | --- |
| `sections` | `2` | `2` |
| `duplicate_groups` | `0` | `1` |
| `unapproved_groups` | `0` | `1` |
| `redundant_known_tokens` | `0` | `4` |
| `redundant_unknown_counts` | `0` | `0` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## 命令行参考

```text
sectionecholens [-h] [--version] [--json] input
```

使用 `--json` 输出结构化报告，`--version` 查看版本，`-h` 显示帮助。

| 退出码 | 含义 |
| ---: | --- |
| 0 | 输入通过了所配置的检查。 |
| 1 | 输入有效，检查结果需要复核。请查看 `details`。 |
| 2 | 命令或输入有误。请查看标准错误流后再试。 |

## 适用范围与限制

只匹配规范化后完全相同的文本，不判断语义是否重复。工具使用已提供的词元数统计冗余，不会自动删除文本。

## 开发验证

仓库的[工作流](.github/workflows/ci.yml)覆盖 Linux、Windows、macOS 和 Python 3.11、3.12。可在干净的环境中从仓库根目录用 Bash 复核。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[测试](tests/) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 许可证

[Zero-Clause BSD (0BSD)](LICENSE)
