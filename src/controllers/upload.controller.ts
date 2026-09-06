import { Request, Response } from 'express';
import fs from 'node:fs';
import { Document } from '../models/Document.model.js';
import { generateFileHashStream } from '../utils/hashFile.util.js';
import { ApiError } from '../utils/ApiError.util.js';
import { ApiResponse } from '../utils/ApiResponse.util.js';
import { asyncHandler } from '../utils/asyncHandler.util.js';
import { redisClient } from '../config/redis.config.js'; 

type MulterRequest = Request & { file?: { path: string } };

export const uploadDocument = asyncHandler(async (req: MulterRequest, res: Response): Promise<void> => {
  if (!req.file) {
    throw new ApiError(400, 'FILE NOT FOUND');
  }

  const filePath = req.file.path;
  

  let shouldKeepFile = false; 

  try {
    const fileHash = await generateFileHashStream(filePath);
    const existingDoc = await Document.findOne({ fileHash });

    if (existingDoc) {
      res.status(200).json(new ApiResponse(200, existingDoc, 'FILE WAS ALREADY UPLOADED'));
      return;
    }

    const newDocument = await Document.create({
      url: filePath,
      status: 'UPLOADED',
      fileHash,
      pages: {
        processedPages: 0,
        totalPages: 0,
      },
    });

    const taskPayload = JSON.stringify({
      documentId: newDocument._id,
      filePath: filePath, 
    });

    await redisClient.lpush('nyayasathi-ocr-queue', taskPayload);
    shouldKeepFile = true;

    res.status(201).json(new ApiResponse(201, newDocument, 'Document registered and queued for processing'));
    
  } finally {
    try {
      if (!shouldKeepFile && filePath && fs.existsSync(filePath)) {
        fs.unlinkSync(filePath);
      }
    } catch (cleanupError) {
      console.error('Failed to cleanup temp file:', cleanupError);
    }
  }
});