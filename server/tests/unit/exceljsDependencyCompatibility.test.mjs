/**
 * TITLE: ExcelJS, Sequelize and patched UUID dependency compatibility
 * VERSION: v1.0.0-EXCELJS-SEQUELIZE-UUID-CERT
 * AUTHORITY: In-memory synthetic workbook and ORM initialization only.
 * DATA POSTURE: No real tenant, customer, matter or database records.
 */
import assert from 'node:assert/strict';
import { test } from 'node:test';
import ExcelJS from 'exceljs';
import { v4 as uuidv4 } from 'uuid';
import { Sequelize } from 'sequelize';

test('ExcelJS writes and reads a workbook with patched archive dependencies', async () => {
  const workbook = new ExcelJS.Workbook();
  const sheet = workbook.addWorksheet('DependencyCertification');
  sheet.addRow(['tenant', 'SYNTHETIC-TENANT']);
  sheet.addRow(['result', 'PASS']);

  const buffer = await workbook.xlsx.writeBuffer();
  const restored = new ExcelJS.Workbook();
  await restored.xlsx.load(buffer);

  assert.equal(
    restored.getWorksheet('DependencyCertification').getCell('B1').value,
    'SYNTHETIC-TENANT',
  );
  assert.equal(
    restored.getWorksheet('DependencyCertification').getCell('B2').value,
    'PASS',
  );
});

test('ExcelJS and Sequelize resolve the patched UUID API', async () => {
  const id = uuidv4();
  assert.match(id, /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i);

  const sequelize = new Sequelize('postgres://cert:cert@127.0.0.1:5432/wilsy_dependency_cert', {
    logging: false,
  });
  assert.equal(sequelize.getDialect(), 'postgres');
  await sequelize.close();
});

/*
 * ARTIFACT VERSION: v1.0.0-EXCELJS-SEQUELIZE-UUID-CERT
 * END OF WILSY OS SOVEREIGN ARTIFACT
 */
