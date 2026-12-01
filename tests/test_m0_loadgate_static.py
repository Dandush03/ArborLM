# ruff: noqa: E501
"""M0 load gate: static test over the package's own code (addendum 2 section 3.3): no autocast, no
torch.compile, no quantisation call, no cast of a module or weight, no set_float32_matmul_precision.
The library is not covered (it contains all of these); it is covered at run time by the gate.
Two tensor widenings are allowlisted by function: the hook's logits row and the library's inv_freq
formula transcribed verbatim. Self-checked tests only."""

from __future__ import annotations

import ast

from studies.m0.loadgate import common

BANNED_ATTR = {"half", "bfloat16", "float", "double", "type_as"}
ALLOWED = {("generation.py", "_hook"), ("dtype_gate.py", "recompute_inv_freq")}


def scan() -> list[tuple[str, int, str, str]]:
    findings: list[tuple[str, int, str, str]] = []

    def visit(node: ast.AST, fname: str, func: str) -> None:
        for child in ast.iter_child_nodes(node):
            inner = child.name if isinstance(child, ast.FunctionDef | ast.AsyncFunctionDef) else func
            if isinstance(child, ast.Call) and isinstance(child.func, ast.Attribute):
                name, owner = child.func.attr, child.func.value
                owner_name = owner.id if isinstance(owner, ast.Name) else None
                if name in BANNED_ATTR and owner_name != "torch":
                    findings.append((fname, child.lineno, func, f".{name}()"))
                if name == "to" and (
                    any(k.arg == "dtype" for k in child.keywords)
                    or any(isinstance(a, ast.Attribute) and isinstance(a.value, ast.Name) and a.value.id == "torch"
                           and a.attr.startswith(("float", "bfloat", "half")) for a in child.args)
                ):
                    findings.append((fname, child.lineno, func, ".to(<dtype>)"))
                if (name == "compile" and owner_name == "torch") or name in (
                    "autocast", "set_float32_matmul_precision", "quantize_dynamic"
                ):
                    findings.append((fname, child.lineno, func, name))
            visit(child, fname, inner)

    for p in sorted(common.PACKAGE_DIR.glob("*.py")):
        if p.name != "selfcheck.py":
            visit(ast.parse(p.read_text()), p.name, "<module>")
    return findings


def test_no_module_cast_autocast_compile_or_quantisation_in_the_package() -> None:
    bad = [f for f in scan() if (f[0], f[2]) not in ALLOWED]
    assert not bad, bad


def test_the_allowlist_is_not_stale() -> None:
    assert {(f[0], f[2]) for f in scan()} == ALLOWED


def test_the_load_recipe_passes_dtype_at_load_and_moves_without_a_dtype() -> None:
    text = (common.PACKAGE_DIR / "load.py").read_text()
    assert "cls.from_pretrained(local, dtype=dtype, **LOAD_KWARGS)" in text
    assert 'model = model.to("mps")' in text
    keywords = {k.arg for node in ast.walk(ast.parse(text)) if isinstance(node, ast.Call) for k in node.keywords}
    assert "device_map" not in keywords
    from studies.m0.loadgate import load

    assert load.LOAD_KWARGS == {"trust_remote_code": False, "local_files_only": True, "attn_implementation": "sdpa"}
