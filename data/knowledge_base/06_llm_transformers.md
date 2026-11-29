# LLMs and Hugging Face Transformers

Large language models generate text by predicting tokens. Text is tokenized before being passed into the model. A token is not necessarily a complete word.

The context window defines how much tokenized information a model can process as input and generation context. Context length and parameter count are different concepts. A model with a 4K context window does not have 4,000 parameters.

Hugging Face Transformers provides tokenizers, model implementations, generation utilities, and support for many transformer architectures.

A tokenizer converts text into token IDs. For chat models, a chat template converts structured messages containing roles such as user and assistant into the model-specific input format.

Generation parameters include max_new_tokens, do_sample, temperature, top_p, and top_k. max_new_tokens limits generated tokens. When do_sample is false, sampling is disabled and generation is generally deterministic unless another decoding strategy is configured.

Temperature controls randomness during sampling. Lower values generally make output more conservative; higher values allow more variation.

Top-p, or nucleus sampling, limits candidate tokens to a probability mass. Lower top-p is more restrictive and higher top-p permits more candidates.

Streaming can be implemented with Transformers streamers. A TextIteratorStreamer can expose generated text incrementally while model.generate runs in another thread.

On Apple Silicon Macs, PyTorch can use the MPS backend when supported. Local inference performance depends on model size, precision, memory, context length, and hardware.

FP16 uses 16-bit floating-point representation and generally requires less memory than FP32. Quantization such as INT8 or INT4 can reduce memory requirements further when supported by the model and runtime.
