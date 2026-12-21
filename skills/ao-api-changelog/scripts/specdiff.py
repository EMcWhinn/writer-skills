"""Compare two OpenAPI YAML files and list the contract differences.

Reports added and removed operations; changed parameters, response codes, and
request bodies; and added, removed, and changed schemas (properties, required
fields, enums).

Requires PyYAML. Run it with -I and pass the spec paths as arguments:

    python3 -I specdiff.py OLD.yaml NEW.yaml
"""
import sys

import yaml

METHODS = {"get", "put", "post", "delete", "patch", "options", "head"}


def load(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def ops(spec):
    out = {}
    for path, item in (spec.get("paths") or {}).items():
        for method, op in item.items():
            if method in METHODS and isinstance(op, dict):
                params = sorted(
                    f"{p.get('in')}:{p.get('name')}" for p in op.get("parameters", []) if isinstance(p, dict)
                )
                resp = sorted(str(c) for c in (op.get("responses") or {}))
                body = op.get("requestBody") or {}
                content = body.get("content", {}) if isinstance(body, dict) else {}
                refs = sorted(
                    str((v.get("schema") or {}).get("$ref", (v.get("schema") or {}).get("type", "")))
                    for v in content.values()
                    if isinstance(v, dict)
                )
                out[f"{method.upper()} {path}"] = {"params": params, "resp": resp, "body": refs}
    return out


def props(schema):
    if not isinstance(schema, dict):
        return {}, set(), {}
    p = schema.get("properties") or {}
    enums = {k: sorted(map(str, v.get("enum"))) for k, v in p.items() if isinstance(v, dict) and v.get("enum")}
    if schema.get("enum"):
        enums["<self>"] = sorted(map(str, schema["enum"]))
    return p, set(schema.get("required") or []), enums


def main(old_path, new_path):
    old, new = load(old_path), load(new_path)
    o_ops, n_ops = ops(old), ops(new)
    print("== OPERATIONS ADDED ==")
    for k in sorted(set(n_ops) - set(o_ops)):
        print("  +", k)
    print("== OPERATIONS REMOVED ==")
    for k in sorted(set(o_ops) - set(n_ops)):
        print("  -", k)
    print("== OPERATIONS CHANGED (params / response codes / request body) ==")
    for k in sorted(set(o_ops) & set(n_ops)):
        a, b = o_ops[k], n_ops[k]
        for field in ("params", "resp", "body"):
            if a[field] != b[field]:
                add = sorted(set(b[field]) - set(a[field]))
                rem = sorted(set(a[field]) - set(b[field]))
                print(f"  ~ {k} [{field}] +{add} -{rem}")
    o_s = (old.get("components") or {}).get("schemas") or {}
    n_s = (new.get("components") or {}).get("schemas") or {}
    print("== SCHEMAS ADDED ==")
    for k in sorted(set(n_s) - set(o_s)):
        print("  +", k)
    print("== SCHEMAS REMOVED ==")
    for k in sorted(set(o_s) - set(n_s)):
        print("  -", k)
    print("== SCHEMAS CHANGED ==")
    for k in sorted(set(o_s) & set(n_s)):
        op, orq, oen = props(o_s[k])
        np_, nrq, nen = props(n_s[k])
        lines = []
        for x in sorted(set(np_) - set(op)):
            lines.append(f"    + property {x}")
        for x in sorted(set(op) - set(np_)):
            lines.append(f"    - property {x}")
        for x in sorted(nrq - orq):
            lines.append(f"    ! now required {x}")
        for x in sorted(orq - nrq):
            lines.append(f"    ! no longer required {x}")
        for x in sorted(set(oen) | set(nen)):
            if oen.get(x) != nen.get(x):
                add = sorted(set(nen.get(x, [])) - set(oen.get(x, [])))
                rem = sorted(set(oen.get(x, [])) - set(nen.get(x, [])))
                lines.append(f"    ~ enum {x} +{add} -{rem}")
        if lines:
            print("  ~", k)
            print("\n".join(lines))
    print("== INFO.VERSION ==", (old.get("info") or {}).get("version"), "->", (new.get("info") or {}).get("version"))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python3 -I specdiff.py OLD.yaml NEW.yaml")
    main(sys.argv[1], sys.argv[2])
