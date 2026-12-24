// Optional TypeScript compiler adapter. Only read files supplied by the index.
const ts = require("typescript");
const fs = require("node:fs");
const path = require("node:path");
const input = JSON.parse(fs.readFileSync(0, "utf8"));
const root = process.cwd();
const files = new Map(Object.entries(input.files).map(([p, s]) => [path.resolve(p), s]));
const cfg = ts.parseConfigFileTextToJson("tsconfig.json", input.config).config || {};
const opts = ts.convertCompilerOptionsFromJson(cfg.compilerOptions || {}, root).options;
const options = {baseUrl: opts.baseUrl || root, paths: opts.paths, allowJs: true,
  noLib: true, types: [], noEmit: true, jsx: ts.JsxEmit.Preserve,
  moduleResolution: ts.ModuleResolutionKind.Node10};
const host = {
  ...ts.createCompilerHost(options),
  fileExists: p => files.has(path.resolve(p)),
  readFile: p => files.get(path.resolve(p)),
  directoryExists: p => [...files.keys()].some(f => f.startsWith(path.resolve(p) + path.sep)),
  getDirectories: () => [], realpath: p => path.resolve(p),
  getSourceFile(p, version) {
    const source = files.get(path.resolve(p));
    if (source !== undefined) return ts.createSourceFile(p, source, version, true);
  }
};
const program = ts.createProgram([...files.keys()], options, host);
const checker = program.getTypeChecker();
const target = program.getSourceFile(path.resolve(input.target));
function original(sym) {
  return sym && sym.flags & ts.SymbolFlags.Alias ? checker.getAliasedSymbol(sym) : sym;
}
const moduleSymbol = target && checker.getSymbolAtLocation(target);
const symbol = moduleSymbol && checker.getExportsOfModule(moduleSymbol)
  .find(s => s.name === input.name);
if (!symbol) process.exit(2);
const consumers = [];
for (const file of program.getSourceFiles()) {
  if (file === target) continue;
  function visit(node) {
    if (ts.isImportDeclaration(node) || ts.isExportDeclaration(node) || ts.isTypeNode(node)) return false;
    if (ts.isIdentifier(node) && original(checker.getSymbolAtLocation(node)) === original(symbol)) return true;
    return ts.forEachChild(node, visit) || false;
  }
  if (visit(file)) consumers.push(path.relative(root, file.fileName));
}
console.log(JSON.stringify(consumers.sort().slice(0, 20)));
