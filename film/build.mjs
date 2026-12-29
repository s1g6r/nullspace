// Builds the home page into site/ and the first study into site/plate/.
import { buildSync } from "esbuild"; import fs from "fs";
const font = fs.readFileSync("node_modules/@fontsource-variable/plus-jakarta-sans/files/plus-jakarta-sans-latin-wght-normal.woff2").toString("base64");
const face = `@font-face{font-family:"Jakarta";font-weight:200 800;font-display:block;src:url(data:font/woff2;base64,${font}) format("woff2")}`;
function page(dir, out) {
  const r = buildSync({ entryPoints: [`${dir}/src/app.js`], bundle: true, minify: true, format: "iife", write: false, loader: { ".json": "json" }, target: "es2022", nodePaths: ["node_modules"] });
  const app = r.outputFiles[0].text.replace(/<\/script/g, "<\\/script");
  const h = fs.readFileSync(`${dir}/src/index.html`, "utf8").replace("/*FONT*/", () => face)
    .replace("/*APP*/", () => `document.fonts.load('600 40px "Jakarta"').then(function(){${app}})`)
    .replaceAll('href="HOME', 'href="../').replaceAll('href="PLATE"', 'href="plate/"');
  fs.mkdirSync(out, { recursive: true }); fs.writeFileSync(`${out}/index.html`, h); console.log(out, (h.length / 1e6).toFixed(2), "MB");
}
page("home", "../site"); page("plate", "../site/plate");
