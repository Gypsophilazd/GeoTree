"""Run the validated CAD script and record completed top-level modelling statements."""
import ast
import json
import runpy
import sys
from pathlib import Path

script = "/app/answer.py"
tree = ast.parse(Path(script).read_text())
operations = {}
for statement in tree.body:
    for node in ast.walk(statement):
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
            continue
        method = node.func.attr
        label = {"addGeometry":"绘制草图", "addConstraint":"添加约束", "recompute":"重算模型", "saveAs":"保存模型"}.get(method)
        if method == "addObject" and node.args and isinstance(node.args[0], ast.Constant):
            label = "创建 " + str(node.args[0].value)
        if label:
            operations[statement.lineno] = label
            break

with open("/out/commands.jsonl","w",buffering=1) as log:
    current = None
    def record(status):
        if current:
            log.write(json.dumps({"line":current,"label":operations[current],"state":status})+"\n")
    def trace(frame,event,arg):
        global current
        if frame.f_code.co_filename != script or frame.f_code.co_name != "<module>":
            return None
        if event == "exception":
            record("失败")
            current = None
        if event in ("line","return") and frame.f_lineno != current:
            record("完成")
            current = frame.f_lineno if event=="line" and frame.f_lineno in operations else None
            record("执行中")
        return trace
    sys.settrace(trace)
    try:
        runpy.run_path(script,run_name="__main__")
        record("完成")
    finally:
        sys.settrace(None)
