import { Request, Response } from 'express';
import { Document } from '../models/Document.model.js';
import { ApiError } from '../utils/ApiError.util.js';
import { ApiResponse } from '../utils/ApiResponse.util.js';
import { asyncHandler } from '../utils/asyncHandler.util.js';

const getAllDocuments = asyncHandler(async (req: Request, res: Response) => {
  const { page, limit } = req.query;
  const pageNO = parseInt(typeof page === 'string' ? page : '1', 10);
  const limitNO = parseInt(typeof limit === 'string' ? limit : '10', 10);

  const skip: number = (pageNO - 1) * limitNO;

  const documents = await Document.find({}).limit(limitNO).skip(skip).sort({ createdAt: -1 });

  const Documentcount = await Document.countDocuments();

  res.status(200).json(
    new ApiResponse(
      200,
      {
        documents,
        pagination: {
          totalDocuments: Documentcount,
          currentPage: pageNO,
          totalPages: Math.ceil(Documentcount / limitNO),
          limit: limitNO,
        },
      },
      'SUCCESSFULLY FETCHED THE DOCUMENTS'
    )
  );
});

const getDocumentById = asyncHandler(async (req: Request, res: Response) => {
  const id = req.params.id;

  const document = await Document.findById(id);

  if (!document) {
    throw new ApiError(404, 'DOCUMENT NOT FOUND');
  }
  res.status(200).json(new ApiResponse(200, document, 'DOCUMENT FETCHED SUCCESSFULLY'));
});

export { getAllDocuments, getDocumentById };
