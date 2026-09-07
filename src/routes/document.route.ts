import { Router } from "express";
import { getAllDocuments,getDocumentById } from "../controllers/document.controller.js";

const router=Router()

router.route('/').get(getAllDocuments)
router.route('/:id').get(getDocumentById);

export default router