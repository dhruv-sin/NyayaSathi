import { Router } from "express";
import { uploadDocument } from "../controllers/upload.controller.js";
import { upload } from "../middlewares/upload.middleware.js";

const router=Router()

router.route("/").post(upload.single('document'),uploadDocument)

export default router