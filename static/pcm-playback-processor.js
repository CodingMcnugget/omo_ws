// pcm-playback-processor.js
class PCMPlaybackProcessor extends AudioWorkletProcessor {
  constructor() {
    super();
    this.queue = new Float32Array(0);
    this.readPos = 0;
    this.channelCount = 1;
    this.port.onmessage = e => {
      const chunk = new Float32Array(e.data);
      // 追加到队列尾
      const newQ = new Float32Array(this.queue.length + chunk.length);
      newQ.set(this.queue);
      newQ.set(chunk, this.queue.length);
      this.queue = newQ;
    };
  }

  process(_, outputs) {
    const out = outputs[0];
    const frameCount = out[0].length;

    for (let ch = 0; ch < this.channelCount; ch++) {
      const channel = out[ch];
      for (let i = 0; i < frameCount; i++) {
        if (this.readPos < this.queue.length) {
          channel[i] = this.queue[this.readPos++];
        } else {
          channel[i] = 0; // 缓冲空时静音
        }
      }
    }

    // 当队列消耗到一定程度时，丢弃已经播放过的数据
    if (this.readPos > 16384) {
      this.queue = this.queue.slice(this.readPos);
      this.readPos = 0;
    }
    return true;
  }
}

registerProcessor('pcm-playback-processor', PCMPlaybackProcessor);
