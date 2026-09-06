import 'dotenv/config';
import { app } from './app.js';
import { DBconnect } from './config/db.config.js';

DBconnect()
  .then(() => {
    const server = app.listen(process.env.PORT || 8000, () => {
      console.log(`APP IS RUNNING CONNECTION SUCCESSFUL`);
    });

    server.on('error', (error: NodeJS.ErrnoException) => {
      console.log(`SERVER NETWORK ERROR: ${error.message}`);
    });
  })
  .catch((err) => {
    console.log(`DATABASE CONNECTION FAILED ERROR:->${err}`);
  });