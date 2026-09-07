import { Router } from "express";
import { uploadDocument } from "../controllers/upload.controller.js";
import { upload } from "../middlewares/upload.middleware.js";
import { getAllDocuments,getDocumentById } from "../controllers/document.controller.js";

const router=Router()

router.route("/").post(upload.single('document'),uploadDocument)

export default router