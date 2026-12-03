# Vendored browser runtime

`transformers.min.js` and its ONNX Runtime WebAssembly files are copied from
`@huggingface/transformers` 3.7.2 (`dist/transformers.min.js`,
`dist/ort-wasm-simd-threaded.jsep.mjs`, and
`dist/ort-wasm-simd-threaded.jsep.wasm`). See `LICENSE` for the upstream license.

The sentiment model weights and tokenizer are still downloaded from the configured
Hugging Face model repository on first use.
