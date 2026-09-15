import axios from 'axios';
import { Request, Response } from 'express';
import { asyncHandler } from '../utils/asyncHandler.util.js'; // Adjust this path to wherever your util lives

interface ChatRequestBody {
    question: string;
    top_k?: number;
}

export const chatWithNyayaSathi = asyncHandler(async (req: Request, res: Response) => {
    const { question, top_k = 3 } = req.body as ChatRequestBody;

    if (!question) {
        return res.status(400).json({ 
            success: false,
            error: "Question is required" 
        });
    }

    console.log(`[NODE] Forwarding question to Python Brain: "${question}"`);

    try {
        // Forward the request to your FastAPI microservice
        const pythonResponse = await axios.post('http://localhost:8000/ask', {
            question: question,
            top_k: top_k
        });

        // Send the Python response back to the frontend
        return res.status(200).json({
            success: true,
            answer: pythonResponse.data.answer,
            sources_used: pythonResponse.data.sources_used
        });

    } catch (error: any) {
        console.error("❌ Gateway Error communicating with ML Worker:", error.message);
        return res.status(500).json({ 
            success: false, 
            error: "Failed to communicate with NyayaSathi AI Engine." 
        });
    }
});