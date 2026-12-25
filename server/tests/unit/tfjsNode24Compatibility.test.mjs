/**
 * TITLE: TensorFlow.js Node 24 CPU and Filesystem Compatibility
 * VERSION: v1.0.1-TFJS-NODE24-CERT
 * AUTHORITY: In-memory synthetic model training and local artifact round-trip only.
 * DATA POSTURE: No tenant data, external services, native TensorFlow binary or network calls.
 */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import * as tf from '@tensorflow/tfjs';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { fileSystemIOHandler } from '../../utils/tfjsFileSystem.js';

test('TensorFlow.js selects the pure JavaScript CPU backend on Node 24', async () => {
  await tf.setBackend('cpu');
  await tf.ready();
  assert.equal(tf.getBackend(), 'cpu');

  const values = tf.tensor1d([2, 3, 4]);
  const squared = values.square();
  try {
    assert.deepEqual(Array.from(squared.dataSync()), [4, 9, 16]);
  } finally {
    values.dispose();
    squared.dispose();
  }
});

test('TensorFlow.js model artifacts round-trip through relative filesystem URLs', async () => {
  await tf.setBackend('cpu');
  await tf.ready();

  const directory = await fs.mkdtemp(path.join(os.tmpdir(), 'wilsy-tfjs-node24-'));
  const relativeDirectory = path.relative(process.cwd(), directory);
  const input = tf.tensor2d([[3, 4], [5, 6]]);
  const model = tf.sequential({
    layers: [tf.layers.dense({ inputShape: [2], units: 1, useBias: true })],
  });
  let restored;

  try {
    const kernel = tf.tensor2d([[1], [2]]);
    const bias = tf.tensor1d([0]);
    try {
      model.setWeights([kernel, bias]);
    } finally {
      kernel.dispose();
      bias.dispose();
    }

    const expectedTensor = model.predict(input);
    let expected;
    try {
      expected = Array.from(await expectedTensor.data());
    } finally {
      expectedTensor.dispose();
    }

    await model.save(fileSystemIOHandler(`file://${relativeDirectory}`));
    restored = await tf.loadLayersModel(
      fileSystemIOHandler(`file://${path.join(relativeDirectory, 'model.json')}`),
    );
    const actualTensor = restored.predict(input);
    let actual;
    try {
      actual = Array.from(await actualTensor.data());
    } finally {
      actualTensor.dispose();
    }

    assert.deepEqual(actual, expected);
    assert.ok((await fs.stat(path.join(directory, 'weights.bin'))).size > 0);
  } finally {
    restored?.dispose();
    input.dispose();
    model.dispose();
    await fs.rm(directory, { recursive: true, force: true });
  }
});

test('TensorFlow.js filesystem IO rejects weight shards outside the model directory', async () => {
  const root = await fs.mkdtemp(path.join(os.tmpdir(), 'wilsy-tfjs-path-guard-'));
  const modelDirectory = path.join(root, 'model');
  await fs.mkdir(modelDirectory, { recursive: true });
  await fs.writeFile(path.join(root, 'outside.bin'), Buffer.from([1, 2, 3]));
  await fs.writeFile(
    path.join(modelDirectory, 'model.json'),
    JSON.stringify({
      modelTopology: {},
      weightsManifest: [{ paths: ['../outside.bin'], weights: [] }],
    }),
  );

  try {
    await assert.rejects(
      fileSystemIOHandler(path.join(modelDirectory, 'model.json')).load(),
      /TFJS_WEIGHT_PATH_OUTSIDE_MODEL_DIRECTORY/,
    );
  } finally {
    await fs.rm(root, { recursive: true, force: true });
  }
});

/*
 * ARTIFACT VERSION: v1.0.1-TFJS-NODE24-CERT
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
