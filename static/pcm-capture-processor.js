// pcm-capture-processor.js
class PCMCaptureProcessor extends AudioWorkletProcessor {
  constructor() {
    super();
    this.bufferSize = 512;                // 改大到 512
    this._buffer = new Float32Array(this.bufferSize);
    this._writeIndex = 0;
  }

  process(inputs) {
    const input = inputs[0][0];           // 单声道
    if (!input) return true;
    for (let i = 0; i < input.length; i++) {
      this._buffer[this._writeIndex++] = input[i];
      if (this._writeIndex === this.bufferSize) {
        // 发 Float32Array
        this.port.postMessage(this._buffer.buffer, [this._buffer.buffer]);
        this._buffer = new Float32Array(this.bufferSize);
        this._writeIndex = 0;
      }
    }
    return true;
  }
}

registerProcessor('pcm-capture-processor', PCMCaptureProcessor);
