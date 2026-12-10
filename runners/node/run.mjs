import { run } from './harness.mjs';
const [, , name, cases, out] = process.argv;
const mod = await import(`./${name}.mjs`);
await run(mod.default, cases, out);
