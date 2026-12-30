import mongoose from 'mongoose';

const dailyLogSchema = new mongoose.Schema(
  {
    date: { type: String, required: true },
    subject: { type: String, required: true },
    topic: { type: String, default: '' },
    hours: { type: Number, default: 0 },
    pyqsAttempted: { type: Number, default: 0 },
    pyqsCorrect: { type: Number, default: 0 },
    accuracy: { type: Number, default: 0 },
    difficulty: { type: String, default: 'Medium' },
  },
  { timestamps: true }
);

export default mongoose.model('DailyLog', dailyLogSchema);
