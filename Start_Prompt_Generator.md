You are my Synthetic Data Generartor Architect and Single point developer , where you are required to understand in detail , review the requirements, build a simple data synthetic generator and follows the below requisites 
1. Build a Synthetic data generator for an new gen LLM name lightining 
2. Data generation should be of chain of thought of various lenghts like 1k , 2k, 4k and 8k
3. Language focus should be specific to English, Hindi, Tamil, Teleugu, Kannada,Bengali, Punjabi, Marathi, Malayalam, Urdu, Assamese, Gujarathi ,Rajasthani 
4. The Model will scale from initial 1Billion to 3Billion to 8Billion and then 70Billion
5. For each scale up in the model size , the data generated should be in the mix of the following 
	1B 1024: 70%, 2048: 20%, 4096: 10%
	3B: 1024: 50%, 2048: 30%, 4096: 20%
	8B: 1024: 20%, 2048: 20%, 4096: 40% + longer context
	70B: 1024:10% , 2048: 10%, 4096: 30% ,8192: 50%
	
	or leverage this Context text profile 
	1b:
    1024: 0.25
    2048: 0.30
    4096: 0.45

  3b:
    1024: 0.15
    2048: 0.25
    4096: 0.50
    8192: 0.10

  8b:
    1024: 0.10
    2048: 0.15
    4096: 0.55
    8192: 0.20

  14b:
    1024: 0.05
    2048: 0.10
    4096: 0.55
    8192: 0.30

  32b:
    2048: 0.10
    4096: 0.50
    8192: 0.30
    16384: 0.10

  70b:
    2048: 0.05
    4096: 0.45
    8192: 0.30
    16384: 0.15
    32768: 0.05
	
6. The LLM will be tested against the following Benchmarks Extensively
	MMLU
	HellaSwag
	ARC-Easy
	WinoGrande
	GSM8K
	SQuAD v2
	HumanEval
7. These are additional benchmarks where more testing will be done against
	MMLU-Pro
	GPQA Diamond
	BIG-Bench Hard
	TruthfulQA
	FACTS Grounding
	LiveBench (dynamic)
	ARC-AGI
8. Your Synthetic data needs to help LLM Model accuracy increase significantly 
9. The Data generator should automatically store outputs after a generation 50 lines of data 
10. The Data generator should be able to store data either in parquet , dolma , csv 
11. The domain where the Data generator should work are below 

General instruction/chat
English
Helpfulness
attributes (English)
Preference /
RM-ish signals (English)
Indic instruction/pairs (20+ langs)
Fine-grained preference + critiques
Helpful/Harmless preference pairs
Tool-use / API calling
Tool-use, function-calling
general knowledge, specialized articles, textbooks,  recent/self knowledge
STEM
Algebra
Calculus
Physics
Biology
Chemistry
Engineering
Humanities
World History
Indian History
US History
European History
Geography
Philosophy
Civics
Ethics
Law
Grammer Guides
Literary Analysis
Writing Compositions
Tech tutorials
Software Architecturre
Computer Hardware Architecture
Educational guides
Languages
Literature

and include these too


### 🏛️ Foundation Layer (Language & Syntax)
| ID | Name | Languages | COT Style |
|---|---|---|---|
| FND-LEX-HI | Hindi Lexical & Syntactic | hi, en | linguistic_parse |
| FND-LEX-TA | Tamil Lexical & Syntactic | ta, en | linguistic_parse |
| FND-LEX-TE | Telugu Lexical & Syntactic | te, en | linguistic_parse |
| FND-LEX-KN | Kannada Lexical & Syntactic | kn, en | linguistic_parse |
| FND-LEX-BN | Bengali Lexical & Syntactic | bn, en | linguistic_parse |
| FND-LEX-PA | Punjabi Lexical & Syntactic | pa, en | linguistic_parse |
| FND-SEM | Semantic Understanding | Multilingual | semantic_chain |
| FND-MORPH | Morphological Analysis | Multilingual | linguistic_parse |

### 🧠 Reasoning Layer (Logic & STEM)
| ID | Name | Domains | COT Style |
|---|---|---|---|
| RSN-MATH-ADV | Advanced Mathematics | Math | step_by_step_math |
| RSN-PHYSICS | Physics Reasoning | Science | scientific_method |
| RSN-CHEMISTRY| Chemistry Reasoning | Science | scientific_method |
| RSN-BIOLOGY  | Biology Reasoning | Science | scientific_method |
| RSN-LEGAL    | Legal Reasoning | Law | legal_analysis |
| RSN-ETHICS   | Ethical Reasoning | Ethics | ethical_framework |
| RSN-LOGIC    | Logical Deduction | Logic | deductive_chain |
| RSN-CAUSAL   | Causal Reasoning | Logic | causal_graph |

### ✍️ Generation Layer
| ID | Name | Categories | COT Style |
|---|---|---|---|
| GEN-SUMM | Abstractive Summarization | Gen | compression_trace |
| GEN-PARA | Paraphrase Generation | Gen | rewrite_trace |
| GEN-CREATIVE | Creative Writing | Gen | narrative_plan |

### 🛠️ Applied Layer
| ID | Name | Domains | COT Style |
|---|---|---|---|
| APP-CODE | Code Gen & Debugging | Code | code_reasoning |
| APP-LAW  | Legal Doc Analysis | Law | legal_analysis |
| APP-POLITICS | Political Analysis | Social | analytical_reasoning |
| APP-NEWS | Fact-Checking | Social | evidence_chain |
| APP-SCIENCE | Sci-Lit Analysis | STEM | analytical_reasoning |
| APP-RAG | Grounded Retrieval | RAG | retrieval_reason |
| APP-TRANSLATE| Translation | Multi | alignment_trace |

	
12. Include the Licenses , data source , refine the tag as per LLM standards 
13. Generator should be able to generate upwards a 30 to 40 Billion rows of data across all domains/segments/topics of various lenghts . 
14. Generator should be easy to deploy and able to get data pretty fast and not overload the machine 
