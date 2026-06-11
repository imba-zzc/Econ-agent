from __future__ import annotations

from pathlib import Path

from econ_mcp_server.research_registry import list_research_methods


def _cell(value: object) -> str:
    if isinstance(value, list):
        text = ", ".join(str(item) for item in value)
    else:
        text = str(value)
    return text.replace("|", "\\|").replace("\n", " ")


def render_registry() -> str:
    methods = list_research_methods()
    lines = [
        "# Method Registry",
        "",
        "This table is generated from `src/econ_mcp_server/research_registry.py`.",
        "It separates implemented tools, runnable scaffolds, and reference methods",
        "so the project can avoid overstating causal, structural, or forecasting",
        "claims.",
        "",
        "| Method | Status | Category | Use case | Required data | Identification | Next step |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for method_id, method in sorted(methods.items()):
        lines.append(
            "| "
            + " | ".join(
                [
                    f"`{method_id}`",
                    _cell(method["status"]),
                    _cell(method["category"]),
                    _cell(method["use_for"]),
                    _cell(method["required_data"]),
                    _cell(method["identification"]),
                    _cell(method["next_step"]),
                ]
            )
            + " |"
        )
    lines.extend(
        [
            "",
            "## Status Definitions",
            "",
            "- `implemented`: available as a runnable MCP tool or workflow component.",
            "- `scaffold`: method selection, data design, or design-matrix support exists,",
            "  but production estimation or inference still needs to be added.",
            "- `reference`: included as research context or an explicit upgrade path.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    output = Path("docs/method_registry.md")
    output.write_text(render_registry(), encoding="utf-8")
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
