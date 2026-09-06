import { Redis } from 'ioredis';

// Initialize the Redis client using the URI from our environment variables
export const redisClient = new Redis(process.env.REDIS_URI as string, {
  maxRetriesPerRequest: null,
});

redisClient.on('connect', () => {
  console.log('CONNECTED TO REDIS (UPSTASH)');
});

redisClient.on('error', (err) => {
  console.error('REDIS CONNECTION ERROR:', err);
});