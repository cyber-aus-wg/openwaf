"""Replace real test-host identifiers in evidence text with neutral placeholders.

Keys are the literal values seen on the host (address, host name, account);
values are the placeholders written into the exported proof. Longer keys are
replaced first so that a name containing another name is not cut in half.
"""
import sys


def sanitise_text(text, replacements):
    for key in replacements:
        if not key:
            raise ValueError("empty key would match everywhere")
    for key in sorted(replacements, key=len, reverse=True):
        text = text.replace(key, replacements[key])
    return text


def main(argv):
    if len(argv) < 2:
        print("usage: sanitise.py FILE [FILE...]  (replacements as KEY=VALUE in SANITISE_MAP env)", file=sys.stderr)
        return 2
    import os
    pairs = [p for p in os.environ.get("SANITISE_MAP", "").split("\n") if p.strip()]
    mapping = dict(p.split("=", 1) for p in pairs)
    for path in argv[1:]:
        with open(path, encoding="utf-8", errors="replace") as handle:
            text = handle.read()
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(sanitise_text(text, mapping))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
