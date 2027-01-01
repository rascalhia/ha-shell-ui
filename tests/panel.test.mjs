// Pure functions of the panel. Run with: node --test tests/panel.test.mjs
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

const file = new URL("../custom_components/shell_ui/frontend/shell-ui-panel.js", import.meta.url);
const source = readFileSync(file, "utf8");
const { tokenize, diffLines } = new Function(
  "HTMLElement", "customElements",
  `${source}; return { tokenize, diffLines };`,
)(class {}, { get: () => true });

const kinds = (code, interpreter = "bash") =>
  tokenize(code, interpreter).filter(([, k]) => k).map(([t, k]) => `${k}:${t}`);

test("coloring never changes the code", () => {
  const samples = [
    "", "\n", "#!/bin/bash\nif [ \"$a\" ]; then echo 'x'; fi # end\n", "echo \"open $x\nmore", "echo 'open", "a#b $# ${x:-\"y\"} ${open",
    "cat <<EOF\nit's $x\nEOF\necho it", "cat <<EOF\nnever closed", "\\", "\"\\", "x='''a\n''' + f\"{b}\" # c", "{{ states('a') }} {% if", "😀 \"é$ç\" \t\r",
  ];
  for (const code of samples)
    for (const interpreter of ["bash", "sh", "python3", "command"])
      assert.equal(tokenize(code, interpreter).map(([t]) => t).join(""), code);
  // Random pieces, to look for inputs nobody thought of
  const parts = ["'", '"', "$", "${", "}", "#", "\\", "\n", " ", "<<E", "E", "{{", "}}", "{%", "a", "1", '"""', "if", ";", "`"];
  let seed = 7;
  const next = () => (seed = (seed * 16807) % 2147483647);
  for (let n = 0; n < 3000; n++) {
    const code = Array.from({ length: next() % 25 }, () => parts[next() % parts.length]).join("");
    for (const interpreter of ["bash", "python3", "command"])
      assert.equal(tokenize(code, interpreter).map(([t]) => t).join(""), code);
  }
});

test("shell", () => {
  assert.deepEqual(kinds('for i in 1; do echo "$i a" # note\ndone'), [
    "key:for", "key:in", "num:1", "key:do", 'str:"', "var:$i", 'str: a"', "com:# note", "key:done",
  ]);
  assert.deepEqual(kinds("curl x#y --in $#"), ["var:$#"]);
  assert.deepEqual(kinds("cat <<'EOF'\nit's\nEOF\nexit 1"), ["str:<<'EOF'\nit's\nEOF", "key:exit", "num:1"]);
});

test("python and templates", () => {
  assert.deepEqual(kinds("import os  # x\nprint('a', 1)", "python3"), ["key:import", "com:# x", "str:'a'", "num:1"]);
  assert.deepEqual(kinds("echo {{ a }} 'b'", "command"), ["var:{{ a }}", "str:'b'"]);
});

test("long scripts are not slow", () => {
  const code = "echo \"$a\" # x\n".repeat(7000);
  const start = performance.now();
  assert.equal(tokenize(code, "bash").length, 1);
  tokenize(code.slice(0, 29000), "bash");
  tokenize("\"".repeat(29999), "bash");
  tokenize("${".repeat(14000), "bash");
  tokenize("<<a ".repeat(7000), "bash");
  assert.ok(performance.now() - start < 1500);
});

test("comparison", () => {
  const show = (a, b) => diffLines(a, b).map(([k, l]) => k + l).join("|");
  assert.equal(show("a\nb\nc", "a\nx\nc"), "=a|-b|+x|=c");
  assert.equal(show("a\nb", "a\nb"), "=a|=b");
  assert.equal(show("a", "a\nb"), "=a|+b");
  assert.equal(show("a\nb\nc\nd", "b\nc\nx\nd"), "-a|=b|=c|+x|=d");
  assert.equal(show("a\na", "a"), "=a|-a");
  // Each side can be rebuilt from the result
  const a = Array.from({ length: 300 }, (_, i) => (i * 7) % 11).join("\n");
  const b = Array.from({ length: 280 }, (_, i) => (i * 5) % 13).join("\n");
  const d = diffLines(a, b);
  const side = (k) => d.filter(([x]) => x === "=" || x === k).map(([, l]) => l).join("\n");
  assert.equal(side("-"), a);
  assert.equal(side("+"), b);
});
