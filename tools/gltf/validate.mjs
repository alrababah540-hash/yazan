// Khronos glTF-Validator on a GLB. Exit 1 on any error. Prints a one-line JSON summary.
import { readFileSync } from 'node:fs';
import validator from 'gltf-validator';
const file = process.argv[2];
const report = await validator.validateBytes(new Uint8Array(readFileSync(file)), { maxIssues: 50 });
const i = report.issues;
const info = report.info || {};
console.log(JSON.stringify({ file, errors: i.numErrors, warnings: i.numWarnings, infos: i.numInfos,
  extensionsUsed: info.extensionsUsed || [], drawCalls: info.drawCallCount, tris: info.totalTriangleCount,
  materials: info.materialCount, animations: info.animationCount,
  messages: i.messages.filter((m) => m.severity <= 1).slice(0, 10).map((m) => `${m.code} ${m.pointer || ''}`) }));
process.exit(i.numErrors ? 1 : 0);
