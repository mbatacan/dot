#!/usr/bin/env node
/**
 * Test protection hook (PreToolUse)
 * Warns (non-blocking) when writing a test file with no tests, or when
 * an edit removes all test functions from a test file.
 * Exit 1 = non-blocking warning, Exit 0 = pass.
 */

const TEST_FILE_PATTERN =
  /test_[\w.]+\.py$|[\w.]+_test\.py$|[\w.]+\.test\.(ts|tsx|js|jsx)$|[\w.]+\.spec\.(ts|tsx|js|jsx)$/;

const PY_TEST_FN = /def test_/;
const JS_TEST_FN = /\bit\s*\(|describe\s*\(|test\s*\(/;

function hasTests(content) {
  return PY_TEST_FN.test(content) || JS_TEST_FN.test(content);
}

async function main() {
  const chunks = [];
  for await (const chunk of process.stdin) chunks.push(chunk);
  const input = JSON.parse(Buffer.concat(chunks).toString());

  const toolInput = input.tool_input || {};
  const toolName = input.tool_name || "";
  const filePath = toolInput.file_path || toolInput.path || "";

  if (!TEST_FILE_PATTERN.test(filePath)) {
    process.exit(0);
  }

  // Writing a new test file with no test functions
  if (toolName === "Write") {
    const content = toolInput.content || "";
    if (!hasTests(content)) {
      console.log(
        `[write-guard] Warning: Writing test file "${filePath}" with no detected test functions.\n` +
          `Ensure tests are added (def test_*, it(), describe(), or test()).`
      );
      process.exit(1);
    }
  }

  // Editing a test file — warn if all test functions are being removed
  if (/^(Edit|MultiEdit)$/.test(toolName)) {
    const oldStr = toolInput.old_string || "";
    const newStr = toolInput.new_string || "";
    if (hasTests(oldStr) && !hasTests(newStr)) {
      console.log(
        `[write-guard] Warning: Edit to "${filePath}" removes all test functions from the replaced block.\n` +
          `Verify this is intentional and tests remain elsewhere in the file.`
      );
      process.exit(1);
    }
  }

  process.exit(0);
}

main().catch(() => process.exit(0));
