import express from 'express';
import uploadRouter from './routes/upload.route.js';
import documentRouter from './routes/document.route.js'

const app = express();
app.use(express.json({ limit: '50mb' }));
app.use(express.urlencoded({ extended: true, limit: '20kb' }));
app.use(express.static('public'));

app.use('/api/v1/documents', uploadRouter);
app.use('/api/v1/documents', documentRouter);

export{app}