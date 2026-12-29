import { buildSync } from "esbuild"; import fs from "fs";
const r = buildSync({ entryPoints: ["src/app.js"], bundle: true, minify: true, format: "iife", write: false, loader: { ".json": "json" }, target: "es2022" });
const font = fs.readFileSync("node_modules/@fontsource-variable/plus-jakarta-sans/files/plus-jakarta-sans-latin-wght-normal.woff2").toString("base64");
let h = fs.readFileSync("src/index.html", "utf8");
h = h.replace("/*FONT*/", () => `@font-face{font-family:"Jakarta";font-weight:200 800;font-display:block;src:url(data:font/woff2;base64,${font}) format("woff2")}`).replace("/*APP*/", () => "document.fonts.load('600 40px \"Jakarta\"').then(function(){" + r.outputFiles[0].text.replace(/<\/script/g, "<\\/script") + "})");
fs.writeFileSync("../site/index.html", h); console.log((h.length / 1e6).toFixed(2), "MB");
