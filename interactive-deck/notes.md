# Grounded Agentic AI Notes

Primary source: [COL772 Agentic AI Systems](https://www.cse.iitd.ac.in/~mausam/courses/col772/spring2026/lectures/20-agents.pdf)

Supporting source: DeepLearning.AI Agentic AI learner slides, especially Module 4 on evaluations, traces, and error analysis. The community team warns that these learner slides are unmaintained and may contain missing or incorrect information.

Professional framing sources:

- [DG1001 Agentic Coding Presentation](https://github.com/DG1001/agentic-coding-presentation/blob/main/README.md): context engineering, professional governance, quality gates, and critical evaluation
- [Cisco Live BRKETI-1008](https://www.ciscolive.com/c/dam/r/ciscolive/global-event/docs/2025/pdf/BRKETI-1008.pdf): graduated autonomy, limited tool sets, human approvals, safety, and governance

## Core Thread

1. An LLM call is the atomic unit: prompt in, text out. It is stateless and non-deterministic.
2. A compound AI system adds modules and control flow around model calls.
3. A pipeline follows a fixed program. An agent follows a policy that maps observed state to action.
4. Coding agents make this distinction concrete because repositories, terminals, compilers, and tests provide environmental feedback.
5. Execution-based evaluation is grounded and objective. LLM-as-judge evaluation is flexible, but not grounded in the same way.
6. Autonomy is graduated. The useful level depends on the task, permissions, risk, and available quality gates.

## Practical Synthesis

For a coding-agent task, define:

- The observable behavior that must change
- Relevant context and boundaries
- Available actions and approvals
- Executable validation
- A stop condition and review expectations
- Trace inspection that helps locate the step responsible for a failure
- Human approvals at transitions with material security, architecture, dependency, or deployment risk

This practical guidance combines the IIT Delhi lecture's policy, tool-use, and evaluation model; DeepLearning.AI Module 4's treatment of evals and traces; Cisco's graduated-autonomy and human-approval framing; and DG1001's professional governance themes.
