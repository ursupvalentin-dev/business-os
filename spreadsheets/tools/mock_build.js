// Runs build_sheet.js against a fake Google API and saves what it would send. usage: node mock_build.js spec.json out.json
const Module = require("module"), path = require("path"), fs = require("fs");
const scripts = path.resolve(__dirname, "../../.claude/skills/sheetsmith/scripts");
const [spec, out] = process.argv.slice(2).map((p) => path.resolve(p));
const log = { create: null, values: [], requests: [] };
const spreadsheets = {
  create: async ({ requestBody }) => {
    log.create = requestBody;
    const sheets = (requestBody.sheets || []).map((s, i) => ({ properties: { sheetId: i, ...s.properties } }));
    return { data: { spreadsheetId: "MOCK", spreadsheetUrl: "https://mock/", sheets } };
  },
  get: async () => ({ data: { sheets: log.create.sheets.map((s, i) => ({ properties: { sheetId: i, ...s.properties } })) } }),
  batchUpdate: async ({ requestBody }) => { log.requests.push(...requestBody.requests); return { data: { replies: [] } }; },
  values: { batchUpdate: async ({ requestBody }) => { log.values.push(...requestBody.data); return { data: {} }; } },
};
const load = Module._load;
Module._load = function (r, ...a) {
  if (r === "googleapis") return { google: { sheets: () => ({ spreadsheets }), auth: { OAuth2: class { setCredentials() {} } } } };
  if (r === "./google_auth") return { loadAuth: () => ({}) };
  return load.call(this, r, ...a);
};
process.on("exit", () => fs.writeFileSync(out, JSON.stringify(log)));
process.argv = [process.argv[0], path.join(scripts, "build_sheet.js"), spec];
process.chdir(scripts);
const m = new Module(process.argv[1], null);
m.filename = process.argv[1]; m.paths = Module._nodeModulePaths(scripts);
require.main = m; process.mainModule = m;
m.id = ".";
Module._extensions[".js"](m, m.filename);
