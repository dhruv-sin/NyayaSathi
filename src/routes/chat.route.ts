import { Router } from 'express';
import { chatWithNyayaSathi } from '../controllers/chat.controller.js'; // Adjust path as needed

const router = Router();

// Add this alongside your existing upload routes
router.post('/chat', chatWithNyayaSathi);

export default router;