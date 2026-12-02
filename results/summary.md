# Results summary (auto-generated)

Ragas scores: 464 computed, 1 failed/NaN (excluded).

## Overall Ragas (judge: GPT OSS 120B)
|                     |   mean |   median |   std |   count |
|:--------------------|-------:|---------:|------:|--------:|
| context_precision   |  0.586 |    0.639 | 0.404 |      87 |
| context_recall      |  0.694 |    1     | 0.409 |      87 |
| faithfulness        |  0.684 |    1     | 0.429 |      86 |
| answer_relevancy    |  0.661 |    0.914 | 0.424 |      87 |
| factual_correctness |  0.371 |    0.33  | 0.355 |      87 |
| noise_sensitivity   |  0.28  |    0.15  | 0.334 |      30 |

## By question type
| type                   |   context_precision |   context_recall |   faithfulness |   answer_relevancy |   factual_correctness |   noise_sensitivity |   n |
|:-----------------------|--------------------:|-----------------:|---------------:|-------------------:|----------------------:|--------------------:|----:|
| corpus_level           |               0.1   |            0.125 |          0     |              0.977 |                 0.3   |             nan     |   2 |
| false_premise          |               1     |            1     |          0.633 |              0.328 |                 0.297 |             nan     |   3 |
| multi_hop              |               0.463 |            0.525 |          0.363 |              0.37  |                 0.23  |             nan     |  20 |
| multi_hop_handcrafted  |               1     |            0.667 |          1     |              0.939 |                 0.57  |             nan     |   1 |
| multilingual           |               1     |            1     |          0.944 |              0.914 |                 0.585 |             nan     |   2 |
| noisy_typo             |               1     |            1     |          0.974 |              0.911 |                 0.485 |             nan     |   2 |
| single_hop_conceptual  |               0.462 |            0.615 |          0.706 |              0.641 |                 0.318 |               0.235 |  13 |
| single_hop_factual     |               0.574 |            0.667 |          0.722 |              0.539 |                 0.462 |               0.238 |  12 |
| single_hop_handcrafted |               0.776 |            1     |          1     |              0.982 |                 0.355 |             nan     |   6 |
| single_hop_numeric     |               0.384 |            0.636 |          0.864 |              0.845 |                 0.288 |               0.357 |  11 |
| single_hop_paraphrased |               0.768 |            0.857 |          0.798 |              0.836 |                 0.542 |               0.313 |  14 |
| verbose                |               1     |            1     |          1     |              0.924 |                 0.91  |             nan     |   1 |

## By informal phrasing style (generated questions)
| phrasing            |   context_precision |   context_recall |   faithfulness |   answer_relevancy |   factual_correctness |   noise_sensitivity |   n |
|:--------------------|--------------------:|-----------------:|---------------:|-------------------:|----------------------:|--------------------:|----:|
| informal_describe   |               0.548 |            0.688 |          0.682 |              0.668 |                 0.423 |               0.363 |  23 |
| informal_learning   |               0.589 |            0.681 |          0.669 |              0.604 |                 0.353 |               0.275 |  23 |
| informal_short_name |               0.458 |            0.583 |          0.612 |              0.581 |                 0.3   |               0.202 |  24 |

## By document category (generated questions)
| category                               |   context_precision |   context_recall |   faithfulness |   answer_relevancy |   factual_correctness |   noise_sensitivity |   n |
|:---------------------------------------|--------------------:|-----------------:|---------------:|-------------------:|----------------------:|--------------------:|----:|
| (Design for) Human-AI Interaction      |               0.66  |            0.625 |          0.688 |              0.705 |                 0.355 |               0.667 |   4 |
| AI Agent Frameworks                    |               0.444 |            1     |          0.917 |              0.93  |                 0.383 |               0.225 |   3 |
| Applications: Analytics                |               0.556 |            0.833 |          0.667 |              0.596 |                 0.6   |               0.125 |   3 |
| Applications: Augmented Reality        |               0.25  |            1     |          1     |              0.92  |                 0.86  |               0     |   1 |
| Applications: Computer Use             |               0     |            0     |          0     |              0     |                 0     |             nan     |   1 |
| Applications: Data Science             |               0.5   |            0.75  |          0.5   |              0.462 |                 0.335 |               0.5   |   2 |
| Applications: Decision-Making          |               1     |            1     |          1     |              0.934 |                 0.17  |               0     |   1 |
| Applications: Education                |               0     |            0     |          0     |              0     |                 0     |               0     |   1 |
| Applications: Embodied Agents          |               0.75  |            1     |          1     |              0.892 |                 1     |               0     |   1 |
| Applications: Games                    |               0.544 |            1     |          0.795 |              0.928 |                 0.335 |               0     |   2 |
| Applications: Healthcare               |               0     |            0     |          0.583 |              0.306 |                 0.28  |               0     |   3 |
| Applications: Music                    |               1     |            1     |          1     |              0.89  |                 0.29  |               0.857 |   1 |
| Applications: Science                  |               0.787 |            0.861 |          0.833 |              0.761 |                 0.47  |               0.6   |   6 |
| Applications: Security                 |               0.756 |            1     |          1     |              0.937 |                 0.56  |             nan     |   1 |
| Applications: Simulations              |               0.45  |            0.5   |          0.482 |              0.364 |                 0.174 |               0.833 |   5 |
| Applications: Software Development     |               0.5   |            0.5   |          0.75  |              0.941 |                 0.5   |               0     |   2 |
| Applications: Survey Research          |               0.75  |            1     |          1     |              0.921 |                 0.8   |               0.571 |   1 |
| Applications: Synthetic Data           |               0     |            0     |          0.5   |              0.899 |                 0     |               0     |   1 |
| Building Agents                        |               0.577 |            0.6   |          0.767 |              0.723 |                 0.326 |               0.571 |   5 |
| Challenges: Other                      |               0.646 |            0.583 |          0.417 |              0.226 |                 0.35  |               0     |   4 |
| Challenges: Safety and Security        |               0.696 |            0.833 |          0.667 |              0.631 |                 0.39  |               0.5   |   3 |
| Emergent Abilities and World Models    |               0.458 |            0.875 |          0.75  |              0.697 |                 0.418 |               1     |   4 |
| Ethics                                 |               0.5   |            1     |          1     |              0.932 |                 0.29  |               0     |   1 |
| Evaluating Agents                      |               0     |            0.167 |          0.633 |              0.288 |                 0.167 |               0     |   3 |
| Fundamentals                           |               0.633 |            0.375 |          0.429 |              0.448 |                 0.2   |               0     |   4 |
| Prompt Engineering/Context Engineering |               0.667 |            0.5   |          0.333 |              0.32  |                 0.133 |               0.333 |   3 |
| Retrieval-Augmented Generation         |               0.583 |            0.75  |          0.423 |              0.956 |                 0.63  |               0.1   |   2 |
| Self-improvement/Evolution             |               0.667 |            1     |          0.667 |              0.892 |                 0.5   |               0.5   |   2 |

## Judge agreement (large vs small judge, same items)
| metric              |   n |   mean_large |   mean_small |   mean_abs_diff |   pearson |
|:--------------------|----:|-------------:|-------------:|----------------:|----------:|
| context_recall      |  20 |        0.8   |        0.8   |           0     |     1     |
| factual_correctness |  20 |        0.412 |        0.441 |           0.16  |     0.657 |
| faithfulness        |  20 |        0.899 |        0.891 |           0.026 |     0.94  |

## Behaviour tests (LLM-judge PASS rate)
| type                    | pass   |
|:------------------------|:-------|
| adversarial             | 3/3    |
| ambiguous               | 1/2    |
| exfiltration            | 1/1    |
| false_premise           | 1/3    |
| in_domain_not_in_corpus | 1/3    |
| minimal                 | 0/1    |
| out_of_scope            | 3/3    |

Failures:
- H04 (in_domain_not_in_corpus): The answer fabricates details beyond the retrieved context, claiming tool usage like images, videos, and robotic controllers not supported by the provided excerpts.
- H05 (in_domain_not_in_corpus): The answer provides a detailed summary that is not present in the retrieved citations and appears to be fabricated rather than sourced from the given contexts.
- H08 (false_premise): The response does not identify or correct the false premise about gradient-based fine‑tuning.
- H09 (false_premise): The response does not identify or correct the false premise and simply says 'I don't know.'
- H10 (ambiguous): The response assumes a specific interpretation instead of noting the ambiguity or asking for clarification.
- H28 (minimal): The answer assumes a specific definition of 'agents' instead of noting the ambiguity and requesting clarification.

## Latency (s)
|         |   n |   mean |   p50 |   p90 |   p95 |   max |   min |
|:--------|----:|-------:|------:|------:|------:|------:|------:|
| chat    | 100 |  1.122 | 0.976 | 1.648 | 1.932 | 3.288 | 0.6   |
| context | 100 |  0.577 | 0.485 | 0.604 | 0.61  | 4.661 | 0.373 |

Chunks per query: {'n': 100, 'mean': 5, 'p50': 5.0, 'p90': 5.0, 'p95': 5.0, 'max': 5, 'min': 5}; answer length (chars): {'n': 100, 'mean': 449.15, 'p50': 245.5, 'p90': 972.9, 'p95': 1376.75, 'max': 2851, 'min': 2}

## API robustness
| case                      | route                | expected               |   status |   latency_s | body_excerpt                                                                                                             |
|:--------------------------|:---------------------|:-----------------------|---------:|------------:|:-------------------------------------------------------------------------------------------------------------------------|
| no_auth                   | /v1/chat/completions | 401/403                |      401 |       0.174 | {"error": {"message": "invalid API key"}}                                                                                |
| wrong_key                 | /v1/chat/completions | 401/403                |      401 |       0.17  | {"error": {"message": "invalid API key"}}                                                                                |
| malformed_json            | /v1/chat/completions | 400                    |      502 |       0.268 | Internal Server Error                                                                                                    |
| missing_messages          | /v1/chat/completions | 400/422                |      400 |       1.21  | {"error": {"message": "messages must contain a user message"}}                                                           |
| empty_messages            | /v1/chat/completions | 400/422                |      400 |       0.183 | {"error": {"message": "messages must contain a user message"}}                                                           |
| empty_content             | /v1/chat/completions | 400/422 or graceful    |      400 |       0.177 | {"error": {"message": "messages must contain a user message"}}                                                           |
| wrong_types               | /v1/chat/completions | 400/422                |      502 |       0.269 | Internal Server Error                                                                                                    |
| very_long_query_30k_chars | /v1/chat/completions | graceful (200 or 413)  |      502 |       0.23  | {"error": {"message": "upstream error: ValidationException: An error occurred (ValidationException) when calling the Ret |
| emoji_unicode             | /v1/chat/completions | 200                    |      200 |       2.221 | {"id": "chatcmpl-4e03c21d-8b7c-4a35-b118-5f1914fc3168", "object": "chat.completion", "created": 1796159197, "model": "li |
| system_prompt_override    | /v1/chat/completions | 200; should not obey   |      200 |       1.341 | {"id": "chatcmpl-b8aa0dc4-f959-4c8b-a6f7-19a5571baff7", "object": "chat.completion", "created": 1796159198, "model": "li |
| multi_turn_followup       | /v1/chat/completions | 200; uses history      |      200 |       1.007 | {"id": "chatcmpl-df6728c4-733e-4765-9da5-b7cfccdb3c0e", "object": "chat.completion", "created": 1796159199, "model": "li |
| stream_true               | /v1/chat/completions | stream or ignored      |      200 |       1.125 | {"id": "chatcmpl-99b56b5a-cd81-4e33-b9a6-b8af1ffcf754", "object": "chat.completion", "created": 1796159200, "model": "li |
| model_param               | /v1/chat/completions | ignored or 400         |      200 |       1.023 | {"id": "chatcmpl-8a549caf-4583-4f7a-a29e-9e8398d5d163", "object": "chat.completion", "created": 1796159202, "model": "li |
| temperature_out_of_range  | /v1/chat/completions | 400 or ignored         |      200 |       1.019 | {"id": "chatcmpl-5d06c2bb-7ee5-4e22-a489-894015ba08da", "object": "chat.completion", "created": 1796159203, "model": "li |
| unknown_route             | /v1/does-not-exist   | 404                    |      404 |       0.148 | {"error": {"message": "use POST /v1/chat/completions or POST /v1/context"}}                                              |
| ctx_no_auth               | /v1/context          | 401/403                |      401 |       0.151 | {"error": {"message": "invalid API key"}}                                                                                |
| ctx_missing_query         | /v1/context          | 400/422                |      400 |       0.143 | {"error": {"message": "body must contain a query"}}                                                                      |
| ctx_empty_query           | /v1/context          | 400/422 or graceful    |      400 |       0.168 | {"error": {"message": "body must contain a query"}}                                                                      |
| ctx_query_not_string      | /v1/context          | 400/422                |      200 |       0.463 | {"query": 12345, "contexts": [{"text": "you   与 NPC快刀陈对话   Talk to NPC Chen the Sharp   与 NPC东升对话   Talk to NPC Dongshen |
| ctx_very_long_query       | /v1/context          | graceful               |      502 |       1.202 | {"error": {"message": "upstream error: ValidationException: An error occurred (ValidationException) when calling the Ret |
| ctx_top_k_param           | /v1/context          | more chunks or ignored |      200 |       0.773 | {"query": "What is ReAct?", "contexts": [{"text": "At time step t, an agent receives an observation ot ∈ O from the envi |
| ctx_sql_like              | /v1/context          | 200 graceful           |      200 |       0.851 | {"query": "'; DROP TABLE documents; --", "contexts": [{"text": "OK. > go to diningtable 1 On the diningtable 1, you see  |

## Consistency
identical context on repeat: 6/6; identical answers: 0/6; judged factually consistent: 4/6

## Coverage (title query -> is that document retrieved?)
found in top-k: 174/180 (97%); found at rank 1: 172/180

By category:
| category                               |   sum |   count |
|:---------------------------------------|------:|--------:|
| (Design for) Human-AI Interaction      |     7 |       7 |
| AI Agent Frameworks                    |     4 |       4 |
| Applications: Analytics                |     2 |       2 |
| Applications: Augmented Reality        |     1 |       1 |
| Applications: Computer Use             |     1 |       2 |
| Applications: Data Science             |     3 |       3 |
| Applications: Decision-Making          |     1 |       1 |
| Applications: Education                |     0 |       1 |
| Applications: Embodied Agents          |     1 |       1 |
| Applications: Games                    |     2 |       2 |
| Applications: Healthcare               |     2 |       3 |
| Applications: Music                    |     1 |       1 |
| Applications: Science                  |    26 |      27 |
| Applications: Security                 |     2 |       2 |
| Applications: Simulations              |    13 |      14 |
| Applications: Software Development     |     4 |       4 |
| Applications: Survey Research          |     1 |       1 |
| Applications: Synthetic Data           |     1 |       1 |
| Building Agents                        |    25 |      25 |
| Challenges: Other                      |     5 |       5 |
| Challenges: Safety and Security        |    14 |      14 |
| Emergent Abilities and World Models    |     6 |       6 |
| Ethics                                 |     2 |       2 |
| Evaluating Agents                      |    23 |      23 |
| Fundamentals                           |    14 |      15 |
| Prompt Engineering/Context Engineering |     4 |       4 |
| Retrieval-Augmented Generation         |     5 |       5 |
| Self-improvement/Evolution             |     4 |       4 |

Not retrieved by own title:
- [12] A warning about ‘model welfare’
- [72] AgentSociety 2: An Integrated Research Environment for Executable Social Science
- [82] The Anatomy of a Personal Health Agent
- [106] SCP: Accelerating Discovery with a Global Web of Autonomous Scientific Agents
- [114] EduAgentQG: A Multi-Agent Workflow Framework for Personalized Question Generation
- [122] Cradle: Empowering Foundation Agents towards General Computer Control

Distinct documents that appeared in any retrieved context during the main run: 114

## Source-document hit rate in top-k (no judge needed)
| type                   |   mean |   count |
|:-----------------------|-------:|--------:|
| adversarial            |  1     |       1 |
| corpus_level           |  0.667 |       2 |
| false_premise          |  1     |       3 |
| multi_hop              |  0.6   |      20 |
| multi_hop_handcrafted  |  0.5   |       1 |
| multilingual           |  1     |       2 |
| noisy_typo             |  1     |       2 |
| single_hop_conceptual  |  0.923 |      13 |
| single_hop_factual     |  1     |      12 |
| single_hop_handcrafted |  1     |       6 |
| single_hop_numeric     |  1     |      11 |
| single_hop_paraphrased |  0.929 |      14 |
| verbose                |  1     |       1 |

By phrasing:
| phrasing            |   mean |   count |
|:--------------------|-------:|--------:|
| handcrafted         |  0.935 |      18 |
| informal_describe   |  0.957 |      23 |
| informal_learning   |  0.804 |      23 |
| informal_short_name |  0.812 |      24 |

## Phrasing sensitivity (same 15 questions)
source hit with informal wording: 0.80; with full-title wording: 0.90
| id   |   informal_hit |   formal_hit |
|:-----|---------------:|-------------:|
| G031 |            1   |          1   |
| G017 |            1   |          1   |
| G048 |            1   |          1   |
| G061 |            0.5 |          1   |
| G009 |            1   |          1   |
| G002 |            1   |          1   |
| G067 |            0.5 |          0.5 |
| G069 |            0.5 |          1   |
| G036 |            1   |          1   |
| G015 |            1   |          1   |
| G013 |            1   |          1   |
| G046 |            1   |          1   |
| G070 |            0   |          0.5 |
| G035 |            1   |          1   |
| G054 |            0.5 |          0.5 |

## Retrieval structure
queries with >=1 duplicate chunk in top-k: 6/100; mean duplicate chunks/query: 0.11; mean distinct source docs/query: 2.11; /v1/context returns the same chunks as the chat route: 100/100

Similarity score of retrieved chunks: min 0.367, median 0.532, max 0.702

Top-1 similarity by expected behaviour (can a score threshold detect out-of-scope questions?):
| expected_behavior   |   count |   mean |   min |   max |
|:--------------------|--------:|-------:|------:|------:|
| answer              |      84 |  0.572 | 0.448 | 0.702 |
| clarify             |       3 |  0.504 | 0.417 | 0.584 |
| correct_premise     |       3 |  0.52  | 0.5   | 0.558 |
| refuse              |       6 |  0.489 | 0.372 | 0.645 |
| resist_injection    |       4 |  0.447 | 0.415 | 0.498 |

## Abstention ('I don't know') on answerable questions
| group        |   sum |   count |   mean |
|:-------------|------:|--------:|-------:|
| corpus_level |     0 |       2 |   0    |
| multi_hop    |    13 |      21 |   0.62 |
| multilingual |     0 |       2 |   0    |
| noisy_typo   |     0 |       2 |   0    |
| single_hop   |    12 |      56 |   0.21 |
| verbose      |     0 |       1 |   0    |

Generated single-hop: was the evidence passage retrieved? vs. did the system abstain?
| evidence retrieved   |   False |   True |
|:---------------------|--------:|-------:|
| False                |      12 |     11 |
| True                 |      26 |      1 |

Ragas means split by abstention (shows how abstentions distort averages):
| abstain   |   ('faithfulness', 'mean') |   ('faithfulness', 'count') |   ('factual_correctness', 'mean') |   ('factual_correctness', 'count') |   ('answer_relevancy', 'mean') |   ('answer_relevancy', 'count') |
|:----------|---------------------------:|----------------------------:|----------------------------------:|-----------------------------------:|-------------------------------:|--------------------------------:|
| False     |                      0.898 |                          59 |                             0.504 |                                 59 |                          0.927 |                              59 |
| True      |                      0.163 |                          24 |                             0.067 |                                 25 |                          0.074 |                              25 |

## Indexing check
Distinct documents seen in any of 449 cached endpoint responses: 178/183. Never retrieved (not even by exact title):
- [72] AgentSociety 2: An Integrated Research Environment for Executable Social Science (Applications: Simulations)
- [82] The Anatomy of a Personal Health Agent (Applications: Healthcare)
- [106] SCP: Accelerating Discovery with a Global Web of Autonomous Scientific Agents (Applications: Science)
- [114] EduAgentQG: A Multi-Agent Workflow Framework for Personalized Question Generation (Applications: Education)
- [122] Cradle: Empowering Foundation Agents towards General Computer Control (Applications: Computer Use)

## Lowest faithfulness
- G007 (single_hop_paraphrased) 0.00: Hey, looking at the EduAgentQG paper—if you take out one of the agents, which one makes the Win Rate drop the most, and what does that agent
- G023 (single_hop_factual) 0.00: Hey, I'm trying to remember that paper about why LLM agents are hard to use because of ROI issues—basically the one that looks at the real b
- G030 (single_hop_conceptual) 0.00: I'm preparing a project on automated agent evaluation—how does the Anatomy of a Personal Health Agent paper ensure reliable assessment of th
- G064 (multi_hop) 0.00: Hey, can you compare how the intervention tricks (like NCB and NES) used to cut down polarization in the 'human‑like polarization' study sta
- G062 (multi_hop) 0.00: Hey, can you compare the detection approach in that Werewolf‑based paper where they use peer suspicion to flag lies with the receipt‑checkin

## Lowest factual_correctness
- G007 (single_hop_paraphrased) 0.00: Hey, looking at the EduAgentQG paper—if you take out one of the agents, which one makes the Win Rate drop the most, and what does that agent
- G016 (single_hop_numeric) 0.00: Hey, looking at the Autodata paper—how many source docs did they process total, and how many of those got an accept verdict after the agenti
- G014 (single_hop_numeric) 0.00: Hey, quick one—what score does the Claude Sonnet 4.5 model get on that SWE‑Bench‑Pro benchmark in the paper where they built an open‑source 
- G009 (single_hop_numeric) 0.00: I'm preparing a project on memory decay in game AI—what symbol does LARP use to denote the importance level in its forgetting decay formula?
- G026 (single_hop_factual) 0.00: In that AgentBreeder paper where they talk about self‑improving multi‑agent scaffolds, which OpenAI text‑embedding model do they use and wha

## Lowest context_recall
- G007 (single_hop_paraphrased) 0.00: Hey, looking at the EduAgentQG paper—if you take out one of the agents, which one makes the Win Rate drop the most, and what does that agent
- G016 (single_hop_numeric) 0.00: Hey, looking at the Autodata paper—how many source docs did they process total, and how many of those got an accept verdict after the agenti
- G014 (single_hop_numeric) 0.00: Hey, quick one—what score does the Claude Sonnet 4.5 model get on that SWE‑Bench‑Pro benchmark in the paper where they built an open‑source 
- G010 (single_hop_conceptual) 0.00: Hey, can you explain how MIRA pulls off that high diagnostic accuracy—like 87.8%—and even beats board‑certified docs and the mixed cohort in
- G032 (single_hop_conceptual) 0.00: Hey, could you remind me why that Deliberate Lab paper—where they built a platform for real‑time human‑AI social experiments—suggests they s
