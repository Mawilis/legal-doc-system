import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);

function replaceRequired(source, oldText, newText, label) {
  if (source.includes(newText)) return source;
  if (!source.includes(oldText)) {
    throw new Error(`TFJS_TAR8_PATCH_SOURCE_MISMATCH: ${label}`);
  }
  return source.replace(oldText, newText);
}

const tfjsPackagePath = require.resolve('@tensorflow/tfjs-node/package.json');
const tfjsRoot = path.dirname(tfjsPackagePath);
const tfjsPackage = JSON.parse(fs.readFileSync(tfjsPackagePath, 'utf8'));
if (tfjsPackage.version !== '4.22.0') {
  throw new Error(`TFJS_TAR8_PATCH_UNVALIDATED_VERSION: ${tfjsPackage.version}`);
}

const resourcesPath = path.join(tfjsRoot, 'scripts', 'resources.js');
let resources = fs.readFileSync(resourcesPath, 'utf8');
resources = replaceRequired(
  resources,
  "const request = httpClient.get(options, response => {",
  "const request = httpClient.get(options, async (response) => {",
  'tfjs resources async response callback',
);
resources = replaceRequired(
  resources,
  `    } else if (uri.endsWith('.tar.gz')) {
      response.on('data', chunk => bar.tick(chunk.length))
          .pipe(tar.x({C: destPath, strict: true}))
          .on('close', () => {
            if (callback !== undefined) {
              callback();
            }
          });`,
  `    } else if (uri.endsWith('.tar.gz')) {
      const { Transform } = require('node:stream');
      const progress = new Transform({
        transform(chunk, encoding, done) {
          bar.tick(chunk.length);
          done(null, chunk);
        },
      });
      await tar.extract({
        input: response.pipe(progress),
        cwd: destPath,
        strict: true,
        gzip: true,
      });
      if (callback !== undefined) {
        callback();
      }`,
  'tfjs tar.gz extraction',
);
fs.writeFileSync(resourcesPath, resources);

const nodePreGypEntry = require.resolve('@mapbox/node-pre-gyp', { paths: [tfjsRoot] });
const nodePreGypRoot = path.resolve(path.dirname(nodePreGypEntry), '..');
const nodePreGypPackage = JSON.parse(
  fs.readFileSync(path.join(nodePreGypRoot, 'package.json'), 'utf8'),
);
if (nodePreGypPackage.version !== '1.0.9') {
  throw new Error(`TFJS_TAR8_PATCH_UNVALIDATED_NODE_PRE_GYP: ${nodePreGypPackage.version}`);
}

const installPath = path.join(nodePreGypRoot, 'lib', 'install.js');
let install = fs.readFileSync(installPath, 'utf8');
const oldDownload = [
  "      return new Promise((resolve, reject) => {",
  "        let extractions = 0;",
  "        const countExtractions = (entry) => {",
  "          extractions += 1;",
  "          log.info('install', 'unpacking %s', entry.path);",
  "        };",
  "",
  "        dataStream.pipe(extract(targetDir, countExtractions))",
  "          .on('error', (e) => {",
  "            reject(e);",
  "          });",
  "        dataStream.on('end', () => {",
  "          resolve(`extracted file count: ${extractions}`);",
  "        });",
  "        dataStream.on('error', (e) => {",
  "          reject(e);",
  "        });",
  "      });",
].join('\\n');
const newDownload = [
  "      let extractions = 0;",
  "      const countExtractions = (entry) => {",
  "        extractions += 1;",
  "        log.info('install', 'unpacking %s', entry.path);",
  "      };",
  "",
  "      return extract(dataStream, targetDir, countExtractions)",
  "        .then(() => `extracted file count: ${extractions}`);",
].join('\\n');
install = replaceRequired(
  install,
  oldDownload,
  newDownload,
  'node-pre-gyp remote tar extraction',
);
install = replaceRequired(
  install,
  `function extract(to, onentry) {
  return tar.extract({
    cwd: to,
    strip: 1,
    onentry
  });
}`,
  `function extract(input, to, onEntry) {
  return tar.extract({
    input,
    cwd: to,
    strip: 1,
    onEntry,
    gzip: true,
  });
}`,
  'node-pre-gyp tar extraction helper',
);
install = replaceRequired(
  install,
  `  fs.createReadStream(from).pipe(extract(targetDir, countExtractions))
    .on('close', afterExtract)
    .on('error', afterExtract);`,
  `  extract(fs.createReadStream(from), targetDir, countExtractions)
    .then(() => afterExtract())
    .catch(afterExtract);`,
  'node-pre-gyp local tar extraction',
);
fs.writeFileSync(installPath, install);

console.log(
  'TFJS_TAR8_PATCH_APPLIED',
  JSON.stringify({
    tfjsNode: tfjsPackage.version,
    nodePreGyp: nodePreGypPackage.version,
    tarApi: '8.x promise/input stream',
  }),
);
