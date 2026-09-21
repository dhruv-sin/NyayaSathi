import axios from 'axios';
import { Request, Response } from 'express';
import { asyncHandler } from '../utils/asyncHandler.util.js';
import { ApiError } from '../utils/ApiError.util.js';
import { ChatSession } from '../models/chat.model.js';
import { ApiResponse } from '../utils/ApiResponse.util.js';

interface ChatBodyStructure {
  question: string;
  documentID?: string[];
  sessionID?: string;
}

interface PythonResponse {
  answer: string;
  sources_used: any;
}

const chatWithNyayaSathi = asyncHandler(async (req: Request, res: Response) => {
  const { question, sessionID, documentID } = req.body as ChatBodyStructure;

  if (!sessionID && (!documentID || documentID.length === 0)) {
    throw new ApiError(400, 'SESSION ID OR DOCUMENT ID LIST MUST BE PRESENT');
  }
  if (!question) {
    throw new ApiError(400, 'QUESTION IS REQUIRED');
  }

  let currentSession;

  if (sessionID) {
    currentSession = await ChatSession.findById(sessionID);
    if (!currentSession) {
      throw new ApiError(404, 'CHAT SESSION NOT FOUND');
    }
  } else {
    currentSession = await ChatSession.create({
      documentIds: documentID,
    });
  }

  currentSession.messages.push({ role: 'USER', content: question });
  await currentSession.save();

  const pythonResponse = await axios.post<PythonResponse>('http://localhost:8000/ask', {
    question: question,
    documents: currentSession.documentIds,
    sessionID: currentSession._id,
  });

  currentSession.messages.push({
    role: 'ASSISTANT',
    content: pythonResponse.data.answer,
  });
  await currentSession.save();

 return res.status(200).json(
  new ApiResponse(200, {
    answer: pythonResponse.data.answer,
    sources_used: pythonResponse.data.sources_used,
    sessionID: currentSession._id
  }, "SUCCESS")
);
});

export { chatWithNyayaSathi };
