// 由語音 UI 建立的 AudioWorklet，將瀏覽器音框合成固定大小的區塊再發回。
class MicrophoneCapture extends AudioWorkletProcessor {
    constructor() { super(); this.buffer = new Float32Array(800); this.offset = 0; }
    process(inputs) {
        const channel = inputs[0]?.[0];
        if (channel) for (const sample of channel) {
            this.buffer[this.offset++] = sample;
            if (this.offset === this.buffer.length) {
                this.port.postMessage(this.buffer);
                this.buffer = new Float32Array(800); this.offset = 0;
            }
        }
        return true;
    }
}
registerProcessor('limo-microphone', MicrophoneCapture);
