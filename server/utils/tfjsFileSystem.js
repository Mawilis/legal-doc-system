/**
 * TITLE: Node 24 TensorFlow.js CPU Runtime and Filesystem IO
 * VERSION: v1.0.0-TFJS-NODE24-FILESYSTEM-IO
 * AUTHORITY: In-process model inference/training only.
 * DATA POSTURE: Model artifacts are stored only at caller-selected local paths.
 * RUNTIME: Pure JavaScript TensorFlow.js CPU backend; no native libtensorflow download.
 */
import * as tf from '@tensorflow/tfjs';
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

function resolvePath(location) {
  if (location instanceof URL) return fileURLToPath(location);
  const value = String(location);
  if (value.startsWith('file://')) {
    const parsed = new URL(value);
    if (!parsed.host || parsed.host === 'localhost') return fileURLToPath(parsed);
    return path.resolve(decodeURIComponent(value.slice('file://'.length)));
  }
  return value.startsWith('file:') ? fileURLToPath(new URL(value)) : path.resolve(value);
}

function resolveModelLocation(location) {
  const target = resolvePath(location);
  if (path.extname(target).toLowerCase() === '.json') {
    return { modelJsonPath: target, directory: path.dirname(target) };
  }
  return { modelJsonPath: path.join(target, 'model.json'), directory: target };
}

function asBuffer(value) {
  if (Buffer.isBuffer(value)) return value;
  if (ArrayBuffer.isView(value)) return Buffer.from(value.buffer, value.byteOffset, value.byteLength);
  return Buffer.from(value);
}

function asArrayBuffer(buffer) {
  return buffer.buffer.slice(buffer.byteOffset, buffer.byteOffset + buffer.byteLength);
}

async function resolveWeightPath(directory, relativePath) {
  if (typeof relativePath !== 'string' || !relativePath || path.isAbsolute(relativePath)) {
    throw new Error('TFJS_WEIGHT_PATH_INVALID');
  }

  const root = await fs.realpath(directory);
  const candidate = await fs.realpath(path.resolve(root, relativePath));
  const relative = path.relative(root, candidate);
  if (relative === '..' || relative.startsWith(`..${path.sep}`) || path.isAbsolute(relative)) {
    throw new Error('TFJS_WEIGHT_PATH_OUTSIDE_MODEL_DIRECTORY');
  }

  return candidate;
}

/**
 * TensorFlow.js IOHandler compatible with tf.loadLayersModel and model.save.
 * Supports the standard model.json + weights shard layout emitted by LayersModel.
 */
export function fileSystemIOHandler(location) {
  const { modelJsonPath, directory } = resolveModelLocation(location);

  return {
    async load() {
      const model = JSON.parse(await fs.readFile(modelJsonPath, 'utf8'));
      const manifests = Array.isArray(model.weightsManifest) ? model.weightsManifest : [];
      const weightSpecs = manifests.flatMap((manifest) => manifest.weights || []);
      const weightPaths = manifests.flatMap((manifest) => manifest.paths || []);
      const weightBuffers = await Promise.all(
        weightPaths.map(async (relativePath) => fs.readFile(await resolveWeightPath(directory, relativePath))),
      );
      const weightData = asArrayBuffer(Buffer.concat(weightBuffers));

      return {
        modelTopology: model.modelTopology,
        weightSpecs,
        weightData,
        format: model.format,
        generatedBy: model.generatedBy,
        convertedBy: model.convertedBy,
        trainingConfig: model.trainingConfig,
        signature: model.signature,
        userDefinedMetadata: model.userDefinedMetadata,
      };
    },

    async save(artifacts) {
      await fs.mkdir(directory, { recursive: true });
      const weightBuffers = Array.isArray(artifacts.weightData)
        ? artifacts.weightData.map(asBuffer)
        : [asBuffer(artifacts.weightData)];
      const weightData = Buffer.concat(weightBuffers);
      const modelJson = {
        format: artifacts.format,
        generatedBy: artifacts.generatedBy,
        convertedBy: artifacts.convertedBy,
        modelTopology: artifacts.modelTopology,
        weightsManifest: [{
          paths: ['weights.bin'],
          weights: artifacts.weightSpecs || [],
        }],
      };
      if (artifacts.trainingConfig) modelJson.trainingConfig = artifacts.trainingConfig;
      if (artifacts.signature) modelJson.signature = artifacts.signature;
      if (artifacts.userDefinedMetadata) {
        modelJson.userDefinedMetadata = artifacts.userDefinedMetadata;
      }

      await fs.writeFile(path.join(directory, 'model.json'), JSON.stringify(modelJson));
      await fs.writeFile(path.join(directory, 'weights.bin'), weightData);

      return {
        modelArtifactsInfo: tf.io.getModelArtifactsInfoForJSON(artifacts),
      };
    },
  };
}

export default fileSystemIOHandler;

/*
 * ARTIFACT VERSION: v1.0.0-TFJS-NODE24-FILESYSTEM-IO
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
