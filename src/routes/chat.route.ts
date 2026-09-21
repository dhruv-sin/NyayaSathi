import { Router } from 'express';
import { chatWithNyayaSathi } from '../controllers/chat.controller.js'; // Adjust path as needed

const router = Router();

router.post('/', chatWithNyayaSathi);

export default router;
