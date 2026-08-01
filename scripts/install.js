#!/usr/bin/env node

const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");

const root = path.resolve(__dirname, "..");
const home = process.env.AI_SETUP_HOME ? path.resolve(process.env.AI_SETUP_HOME) : os.homedir();
const appData = process.env.AI_SETUP_HOME
  ? path.join(home, "AppData", "Roaming")
  : process.env.APPDATA || path.join(home, "AppData", "Roaming");
const args = new Set(process.argv.slice(2));
const dryRun = args.has("--dry-run");
const force = args.has("--force");
const installSkills = !args.has("--mcp-only");
const installMcp = !args.has("--skills-only");
const requestedHarness = process.argv.find((arg) => arg.startsWith("--harness="));
const harnesses = new Set(
  (requestedHarness?.slice("--harness=".length) || "all")
    .split(",")
    .map((value) => value.trim().toLowerCase()),
);

const skillTargets = {
  agents: path.join(home, ".agents", "skills"),
  "claude-code": path.join(home, ".claude", "skills"),
  cursor: path.join(home, ".cursor", "skills"),
  codex: path.join(home, ".codex", "skills"),
  "gemini-cli": path.join(home, ".gemini", "skills"),
  "github-copilot": path.join(home, ".copilot", "skills"),
};
const supportedHarnesses = new Set([...Object.keys(skillTargets), "opencode", "all"]);
const invalidHarness = [...harnesses].find((harness) => !supportedHarnesses.has(harness));

function selected(name) {
  return harnesses.has("all") || harnesses.has(name);
}

function log(message) {
  process.stdout.write(`${dryRun ? "[dry-run] " : ""}${message}\n`);
}

function ensureDirectory(directory) {
  if (!dryRun) fs.mkdirSync(directory, { recursive: true });
}

function backup(filePath) {
  if (!fs.existsSync(filePath)) return;
  const stamp = new Date().toISOString().replace(/[:.]/g, "-");
  const destination = `${filePath}.bak-${stamp}`;
  log(`Backup ${filePath} -> ${destination}`);
  if (!dryRun) fs.copyFileSync(filePath, destination);
}

function writeJson(filePath, value) {
  ensureDirectory(path.dirname(filePath));
  backup(filePath);
  log(`Update ${filePath}`);
  if (!dryRun) fs.writeFileSync(filePath, `${JSON.stringify(value, null, 2)}\n`);
}

function readJson(filePath) {
  if (!fs.existsSync(filePath) || fs.readFileSync(filePath, "utf8").trim() === "") {
    return {};
  }
  return JSON.parse(fs.readFileSync(filePath, "utf8"));
}

function stripJsonComments(content) {
  let output = "";
  let inString = false;
  let escaped = false;
  for (let index = 0; index < content.length; index += 1) {
    const char = content[index];
    const next = content[index + 1];
    if (inString) {
      output += char;
      if (escaped) escaped = false;
      else if (char === "\\") escaped = true;
      else if (char === '"') inString = false;
      continue;
    }
    if (char === '"') {
      inString = true;
      output += char;
    } else if (char === "/" && next === "/") {
      while (index < content.length && content[index] !== "\n") index += 1;
      output += "\n";
    } else if (char === "/" && next === "*") {
      index += 2;
      while (index < content.length && !(content[index] === "*" && content[index + 1] === "/")) index += 1;
      index += 1;
    } else {
      output += char;
    }
  }
  return output.replace(/,\s*([}\]])/g, "$1");
}

function copySkills() {
  const sourceRoot = path.join(root, "skills");
  const skills = fs.readdirSync(sourceRoot, { withFileTypes: true }).filter((entry) => entry.isDirectory());
  for (const [harness, targetRoot] of Object.entries(skillTargets)) {
    if (!selected(harness) && !(harness === "agents" && harnesses.has("opencode"))) continue;
    ensureDirectory(targetRoot);
    for (const skill of skills) {
      const source = path.join(sourceRoot, skill.name);
      const destination = path.join(targetRoot, skill.name);
      if (fs.existsSync(destination) && !force) {
        log(`Skip existing ${destination} (use --force to replace)`);
        continue;
      }
      if (fs.existsSync(destination)) {
        const stamp = new Date().toISOString().replace(/[:.]/g, "-");
        const destinationBackup = `${destination}.bak-${stamp}`;
        log(`Backup ${destination} -> ${destinationBackup}`);
        if (!dryRun) fs.renameSync(destination, destinationBackup);
      }
      log(`Install ${skill.name} for ${harness}`);
      if (!dryRun) fs.cpSync(source, destination, { recursive: true });
    }
  }
}

function mergeMcpJson(filePath, rootKey, transform) {
  const config = readJson(filePath);
  const manifest = readJson(path.join(root, "mcp", "servers.json"));
  config[rootKey] = config[rootKey] || {};
  for (const [name, server] of Object.entries(manifest.servers)) {
    if (config[rootKey][name] && !force) {
      log(`Skip existing MCP ${name} in ${filePath}`);
      continue;
    }
    config[rootKey][name] = transform(server);
  }
  writeJson(filePath, config);
}

function installCodexMcp() {
  const filePath = path.join(home, ".codex", "config.toml");
  const manifest = readJson(path.join(root, "mcp", "servers.json"));
  let content = fs.existsSync(filePath) ? fs.readFileSync(filePath, "utf8") : "";
  let changed = false;
  for (const [name, server] of Object.entries(manifest.servers)) {
    const header = `[mcp_servers.${name}]`;
    if (content.includes(header)) {
      if (!force) {
        log(`Skip existing MCP ${name} in ${filePath}`);
        continue;
      }
      const lines = content.split("\n");
      const start = lines.findIndex((line) => line.trim() === header);
      let end = start + 1;
      const envHeader = `[mcp_servers.${name}.env]`;
      while (end < lines.length) {
        const line = lines[end].trim();
        if (line.startsWith("[") && line !== envHeader) break;
        end += 1;
      }
      lines.splice(start, end - start);
      content = lines.join("\n").trimEnd();
    }
    content += `${content.endsWith("\n") || content === "" ? "" : "\n"}\n${header}\n`;
    content += `enabled = true\ncommand = ${JSON.stringify(server.command)}\n`;
    content += `args = ${JSON.stringify(server.args || [])}\n`;
    if (Object.keys(server.env || {}).length) {
      content += `\n[mcp_servers.${name}.env]\n`;
      for (const [key, value] of Object.entries(server.env)) content += `${key} = ${JSON.stringify(value)}\n`;
    }
    changed = true;
  }
  if (!changed) return;
  ensureDirectory(path.dirname(filePath));
  backup(filePath);
  log(`Update ${filePath}`);
  if (!dryRun) fs.writeFileSync(filePath, content);
}

function installOpenCodeMcp() {
  const filePath = path.join(home, ".config", "opencode", "opencode.jsonc");
  const raw = fs.existsSync(filePath) ? fs.readFileSync(filePath, "utf8") : "{}";
  const config = JSON.parse(stripJsonComments(raw));
  const manifest = readJson(path.join(root, "mcp", "servers.json"));
  config.$schema = config.$schema || "https://opencode.ai/config.json";
  config.mcp = config.mcp || {};
  for (const [name, server] of Object.entries(manifest.servers)) {
    if (config.mcp[name] && !force) {
      log(`Skip existing MCP ${name} in ${filePath}`);
      continue;
    }
    config.mcp[name] = {
      type: "local",
      command: [server.command, ...(server.args || [])],
      enabled: true,
      env: server.env || {},
    };
  }
  writeJson(filePath, config);
}

function configureMcp() {
  const stdio = (server) => ({ command: server.command, args: server.args || [], env: server.env || {} });
  if (selected("claude-code")) mergeMcpJson(path.join(home, ".claude", "mcp.json"), "mcpServers", stdio);
  if (selected("cursor")) mergeMcpJson(path.join(home, ".cursor", "mcp.json"), "mcpServers", stdio);
  if (selected("gemini-cli")) mergeMcpJson(path.join(home, ".gemini", "settings.json"), "mcpServers", stdio);
  if (selected("github-copilot")) {
    const vscodePath = process.platform === "win32"
      ? path.join(appData, "Code", "User", "mcp.json")
      : path.join(home, ".config", "Code", "User", "mcp.json");
    mergeMcpJson(vscodePath, "servers", (server) => ({ type: "stdio", ...stdio(server) }));
  }
  if (selected("codex")) installCodexMcp();
  if (selected("opencode")) installOpenCodeMcp();
}

if (args.has("--help")) {
  process.stdout.write(`Usage: node scripts/install.js [options]\n\n`);
  process.stdout.write(`  --harness=all|agents,claude-code,cursor,codex,gemini-cli,github-copilot,opencode\n`);
  process.stdout.write(`  --skills-only  Install only skills\n`);
  process.stdout.write(`  --mcp-only     Configure only MCP servers\n`);
  process.stdout.write(`  --force        Back up and replace existing skills/MCP entries\n`);
  process.stdout.write(`  --dry-run      Show changes without writing\n`);
  process.exit(0);
}

try {
  if (invalidHarness) throw new Error(`Unsupported harness: ${invalidHarness}`);
  if (installSkills) copySkills();
  if (installMcp) configureMcp();
  log("Installation completed. Restart the configured AI applications.");
} catch (error) {
  process.stderr.write(`Installation failed: ${error.message}\n`);
  process.exitCode = 1;
}
