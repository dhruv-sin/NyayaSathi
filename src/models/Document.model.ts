import mongoose, { Schema, Document as MongooseDocument } from 'mongoose';

export interface Idocs extends MongooseDocument {
  url: string;
  status: 'UPLOADED' | 'EXTRACTING_TEXT' | 'CHUNKING' | 'COMPLETED' | 'FAILED';
  pages: {
    processedPages: number;
    totalPages: number;
  };
  failedReason: string | null;
  fileHash: string;
  createdAt: Date;
  updatedAt: Date;
  extractedText?: string;
  chunks?: string[];
}

const DocumentSchema = new Schema<Idocs>(
  {
    url: {
      type: String,
      required: true,
      unique: true,
    },
    status: {
      type: String,
      enum: ['UPLOADED', 'EXTRACTING_TEXT', 'CHUNKING','EMBEDDING', 'COMPLETED', 'FAILED'],
      default: 'UPLOADED',
      required: true,
    },
    pages: {
      processedPages: {
        type: Number,
        required: true,
        default: 0,
      },
      totalPages: {
        type: Number,
        required: true,
      },
    },
    failedReason: {
      type: String,
      default: null,
    },
    fileHash: {
      type: String,
      required: true,
      unique: true,
      index: true,
    },
    extractedText: {
      type: String,
      required: false,
    },
    chunks: {
      type: [String],
      required: false,
      default: [],
    },
  },
  {
    timestamps: true,
  }
);

export const Document = mongoose.model<Idocs>('Document', DocumentSchema);
