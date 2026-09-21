import mongoose, { Schema, Document as MongooseDocument } from 'mongoose';

interface IMessage {
  role: 'USER' | 'ASSISTANT';
  content: string;
  timestamp?: Date;
}
interface IChatSession extends MongooseDocument {
  documentIds: mongoose.Types.ObjectId[];
  messages: IMessage[];
}

const messageSchema = new Schema<IMessage>(
  {
    role: {
      type: String,
      required: true,
      enum: ['USER', 'ASSISTANT'],
    },
    content: {
      type: String,
      required: true,
    },
    timestamp: {
      type: Date,
      default: Date.now,
    },
  },
  {
    _id: false,
  }
);

const chatSessionSchema = new Schema<IChatSession>(
  {
    documentIds: [
      {
        type: Schema.Types.ObjectId,
        ref: 'Document',
      },
    ],
    messages: {
      type: [messageSchema],
    },
  },
  {
    timestamps: true,
  }
);

export const ChatSession = mongoose.model<IChatSession>('ChatSession', chatSessionSchema);
