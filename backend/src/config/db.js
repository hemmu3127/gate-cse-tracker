import mongoose from 'mongoose';
import sqlite3 from 'sqlite3';
import path from 'path';
import fs from 'fs';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const rootDir = path.resolve(__dirname, '../../..');
const sqliteDbPath = path.join(rootDir, 'gate_cse_tracker.db');

export async function connectMongo() {
  const mongoUri = process.env.MONGO_URI || 'mongodb://localhost:27017/gate_cse_tracker';

  try {
    await mongoose.connect(mongoUri, {
      serverSelectionTimeoutMS: 5000,
    });
    console.log('✅ MongoDB connected');
    return true;
  } catch (error) {
    console.warn('⚠️ MongoDB unavailable; continuing with SQLite-backed app data.');
    return false;
  }
}

export async function syncSqliteIfNeeded(Model) {
  if (!fs.existsSync(sqliteDbPath)) {
    return;
  }

  try {
    const existingDocs = await Model.countDocuments();
    if (existingDocs > 0) {
      return;
    }
  } catch (error) {
    return;
  }

  return;
}
