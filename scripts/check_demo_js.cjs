const fs = require("fs");
const vm = require("vm");

const html = fs.readFileSync("demo/index.html", "utf8");
const scripts = [...html.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/gi)]
  .map((match) => match[1])
  .filter((script) => !script.includes("unpkg.com"));

scripts.forEach((script, index) => {
  new vm.Script(script, { filename: `demo/index.html#script${index}` });
});

console.log(`demo JavaScript syntax OK (${scripts.length} inline script blocks)`);
