/**
 * TITLE: TensorFlow.js Node 24 CPU and Filesystem Compatibility
 * VERSION: v1.0.0-TFJS-NODE24-CERT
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
  assert.deepEqual(Array.from(squared.dataSync()), [4, 9, 16]);
  values.dispose();
  squared.dispose();
});

test('TensorFlow.js model artifacts round-trip through the filesystem IOHandler', async () => {
  await tf.setBackend('cpu');
  await tf.ready();

  const directory = await fs.mkdtemp(path.join(os.tmpdir(), 'wilsy-tfjs-node24-'));
  const input = tf.tensor2d([[3, 4], [5, 6]]);
  const model = tf.sequential({
    layers: [tf.layers.dense({ inputShape: [2], units: 1, useBias: true })],
  });

  try {
    model.setWeights([
      tf.tensor2d([[1], [2]]),
      tf.tensor1d([0]),
    ]);
    const expected = Array.from(await model.predict(input).data());

    await model.save(fileSystemIOHandler(directory));
    const restored = await tf.loadLayersModel(fileSystemIOHandler(path.join(directory, 'model.json')));
    const actual = Array.from(await restored.predict(input).data());

    assert.deepEqual(actual, expected);
    assert.ok((await fs.stat(path.join(directory, 'weights.bin'))).size > 0);
  } finally {
    input.dispose();
    model.dispose();
    await fs.rm(directory, { recursive: true, force: true });
  }
});

/*
 * ARTIFACT VERSION: v1.0.0-TFJS-NODE24-CERT
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
