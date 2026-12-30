import mongoose from 'mongoose';

const mockTestSchema = new mongoose.Schema(
  {
    date: { type: String, required: true },
    score: { type: Number, default: 0 },
    accuracy: { type: Number, default: 0 },
    timeTaken: { type: Number, default: 0 },
    weakSubjects: { type: String, default: '' },
    sillyMistakes: { type: Number, default: 0 },
    correctAnswers: { type: Number, default: 0 },
    marksObtained: { type: Number, default: 0 },
    wrongAnswers: { type: Number, default: 0 },
    marksLost: { type: Number, default: 0 },
    questionsSkipped: { type: Number, default: 0 },
    timeOfCompletion: { type: String, default: '' },
  },
  { timestamps: true }
);

export default mongoose.model('MockTest', mockTestSchema);
