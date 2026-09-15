import express from 'express';
import uploadRouter from './routes/upload.route.js';
import documentRouter from './routes/document.route.js'
import chatRouter from './routes/chat.route.js'
const app = express();
app.use(express.json({ limit: '50mb' }));
app.use(express.urlencoded({ extended: true, limit: '20kb' }));
app.use(express.static('public'));

app.use('/api/v1/documents', uploadRouter);
app.use('/api/v1/documents', documentRouter);
app.use('/api/v1/chat', chatRouter);

export{app}