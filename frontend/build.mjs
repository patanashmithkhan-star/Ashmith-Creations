import { build } from "esbuild";
import { copyFile, mkdir } from "node:fs/promises";

const output = "app/static/build";
await mkdir(output, { recursive: true });
const fonts = {
  anton: ["@fontsource/anton", "anton-latin-400-normal.woff2"],
  barlow: ["@fontsource/barlow-condensed", "barlow-condensed-latin-600-normal.woff2"],
  manrope: ["@fontsource-variable/manrope", "manrope-latin-wght-normal.woff2"],
};
for (const [name, [packageName, filename]] of Object.entries(fonts)) {
  await copyFile("node_modules/" + packageName + "/files/" + filename, output + "/" + name + ".woff2");
  await copyFile("node_modules/" + packageName + "/LICENSE", output + "/" + name + "-LICENSE.txt");
}

await build({
  entryPoints: ["frontend/src/index.jsx"], outfile: "app/static/build/portfolio.js",
  bundle: true, target: ["es2020"], format: "esm", jsx: "automatic", minify: true,
  define: { "process.env.NODE_ENV": '"production"' }, legalComments: "eof", logLevel: "info",
});
