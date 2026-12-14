#!/usr/bin/env node
/**
 * Global security hook (PreToolUse)
 * Blocks reads/writes of sensitive files (by path) and prevents writing API
 * tokens, for the Read/Grep/Glob/LS/Write/Edit/MultiEdit tools only — see
 * hooks.json for the exact matcher scope. It does NOT inspect Bash commands,
 * so `Bash("cat .env")` or similar shell access is not covered by this hook.
 * Exit 2 = blocking, Exit 0 = pass.
 */

// All case-insensitive: default macOS/Windows filesystems are case-insensitive,
// so a case-sensitive regex here would let ".ENV" bypass the ".env" block.
const BLOCKED_PATH_PATTERNS = [
  /(^|\/)\.env(\.\w+)?$/i,       // .env, .env.local, .env.production, etc.
  /_secrets(\.\w+)?$/i,          // *_secrets.json, *_secrets.yaml, etc.
  /credentials(\.json|\.csv)?$/i,
  /\.aws[/\\]credentials$/i,
  /\.ssh[/\\]id_(rsa|ed25519|ecdsa|dsa)$/i,
  /\.netrc$/i,
  /keystore\.jks$/i,
  /service_account\.json$/i,
];

const SECRET_CONTENT_PATTERNS = [
  /sk-ant-[A-Za-z0-9\-_]{20,}/,   // Anthropic API key
  /AKIA[0-9A-Z]{16}/,              // AWS access key ID
  /ghp_[A-Za-z0-9]{36}/,          // GitHub personal access token
  /glpat-[A-Za-z0-9\-_]{20}/,     // GitLab PAT
  /xoxb-[A-Za-z0-9\-]{50,}/,      // Slack bot token
];

async function main() {
  const chunks = [];
  for await (const chunk of process.stdin) chunks.push(chunk);
  const input = JSON.parse(Buffer.concat(chunks).toString());

  const toolInput = input.tool_input || {};
  const toolName = input.tool_name || "";

  // Extract the file path from various tool input shapes
  const filePath =
    toolInput.file_path ||
    toolInput.path ||
    toolInput.pattern ||
    "";

  // Block access to sensitive file paths
  if (filePath && BLOCKED_PATH_PATTERNS.some((re) => re.test(filePath))) {
    console.error(
      `[security] Blocked: "${filePath}" matches a sensitive file pattern.\n` +
        `Reference secrets via environment variables rather than reading the file directly.`
    );
    process.exit(2);
  }

  // For writes, scan content for embedded secrets
  if (/Write|Edit|MultiEdit/i.test(toolName)) {
    const content = toolInput.content || toolInput.new_string || "";
    const matched = SECRET_CONTENT_PATTERNS.find((re) => re.test(content));
    if (matched) {
      console.error(
        `[security] Blocked: content appears to contain an API key or secret token.\n` +
          `Use environment variables or a secrets manager instead of hardcoding secrets.`
      );
      process.exit(2);
    }
  }

  process.exit(0);
}

main().catch((err) => {
  console.error("[security] Hook error:", err.message);
  process.exit(0); // fail open on hook errors
});
