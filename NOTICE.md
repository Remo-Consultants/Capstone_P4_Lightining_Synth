# Notice

**lightning-synth** generates **synthetic** text data for training and evaluating the Lightning LLM. The generated datasets:

- Are produced by **local** language models (e.g. Ollama/Llama, or optional cloud APIs if you choose) from prompts defined in this project. The default setup uses no API keys or cloud credits.
- Do not contain verbatim copies of third-party copyrighted texts; they are machine-generated Chain-of-Thought style paragraphs.
- Are intended for research and model training; each row carries a license field (e.g. `CC-BY-4.0`) as a placeholder. If you later seed from external corpora (e.g. Wikipedia), you must annotate each row with the appropriate source and license.
- Can be used freely for the purposes described in the project README, subject to the Apache-2.0 license of the codebase.

This project is not affiliated with any particular LLM vendor. The name "Lightning" refers to the target model for which the synthetic data is generated.
