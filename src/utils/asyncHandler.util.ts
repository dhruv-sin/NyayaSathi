import { Request,Response,RequestHandler,NextFunction } from "express";

 type AsyncController = (
  req: Request,
  res: Response,
  next: NextFunction
) => Promise<any>;

export const asyncHandler=(fn:AsyncController):RequestHandler=>{return (req,res,next)=>{
  Promise.resolve(fn(req,res,next)).catch((err)=>{
    console.log('ERROR :',err)
    next(err)
  })
}}