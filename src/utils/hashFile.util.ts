import crypto from 'node:crypto';
import fs from 'node:fs';
import { pipeline } from 'node:stream/promises';

/**
 * @param filePath - The string path to the file on disk
 * @param algorithm - The hashing algorithm (defaults to sha256)
 * @returns - A Promise resolving to the hex string hash
 */
export const generateFileHashStream = async (
  filePath: string, 
  algorithm: string = 'sha256'
): Promise<string> => {
  const readStream = fs.createReadStream(filePath);
  const hashStream = crypto.createHash(algorithm);

  try {
    await pipeline(readStream, hashStream);
    return hashStream.digest('hex');
  } catch (error) {
    console.error('Stream hashing failed:', error);
    throw new Error('Failed to generate file hash');
  }
};