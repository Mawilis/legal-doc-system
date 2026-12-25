import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import test from 'node:test';

const require = createRequire(import.meta.url);

test('TensorFlow.js native backend remains compatible with Node 24', () => {
  const nodeUtil = require('node:util');
  assert.equal(nodeUtil.isNullOrUndefined(null), true);
  assert.equal(nodeUtil.isNullOrUndefined(undefined), true);
  assert.equal(nodeUtil.isNullOrUndefined(0), false);
  assert.equal(nodeUtil.isArray([1, 2, 3]), true);

  const tf = require('@tensorflow/tfjs-node');
  const input = tf.tensor1d([1, 2, 3]);
  const total = input.sum();

  try {
    assert.equal(total.dataSync()[0], 6);
  } finally {
    total.dispose();
    input.dispose();
  }
});
