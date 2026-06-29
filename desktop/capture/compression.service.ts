import { NativeImage } from 'electron';

export class CompressionService {
  /**
   * Compresses an Electron NativeImage to a JPEG buffer with specified quality.
   */
  public static compressToJpeg(image: NativeImage, quality: number): Buffer {
    // NativeImage.toJPEG returns a Buffer containing the encoded JPEG image
    return image.toJPEG(Math.max(0, Math.min(100, quality)));
  }

  /**
   * Resize image before compression if target dimensions are provided.
   */
  public static processImage(
    image: NativeImage, 
    quality: number, 
    targetWidth?: number, 
    targetHeight?: number
  ): Buffer {
    let processed = image;
    
    if (targetWidth && targetHeight) {
      // Electron's resize returns a new NativeImage
      processed = image.resize({
        width: targetWidth,
        height: targetHeight,
        quality: 'good',
      });
    }

    return this.compressToJpeg(processed, quality);
  }
}
