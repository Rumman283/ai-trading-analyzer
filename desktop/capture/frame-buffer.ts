import { FrameData } from './types';
import { CAPTURE_CONSTANTS } from './constants';

export class FrameBuffer {
  private queue: FrameData[] = [];
  private pool: Buffer[] = [];
  private readonly maxSize: number;

  constructor(maxSize = CAPTURE_CONSTANTS.MAX_FRAME_QUEUE_SIZE) {
    this.maxSize = maxSize;
  }

  public enqueue(frame: FrameData): void {
    if (this.queue.length >= this.maxSize) {
      // Drop oldest frame and recycle its buffer
      const dropped = this.queue.shift();
      if (dropped && dropped.buffer) {
        this.recycleBuffer(dropped.buffer);
      }
    }
    this.queue.push(frame);
  }

  public dequeue(): FrameData | undefined {
    return this.queue.shift();
  }

  public getBufferFromPool(size: number): Buffer {
    // Basic pool strategy: find a buffer large enough, or create a new one
    const index = this.pool.findIndex((b) => b.length >= size);
    if (index !== -1) {
      return this.pool.splice(index, 1)[0];
    }
    return Buffer.alloc(size);
  }

  public recycleBuffer(buffer: Buffer): void {
    if (this.pool.length < this.maxSize) {
      this.pool.push(buffer);
    }
  }

  public clear(): void {
    this.queue = [];
    this.pool = [];
  }

  public size(): number {
    return this.queue.length;
  }
}
