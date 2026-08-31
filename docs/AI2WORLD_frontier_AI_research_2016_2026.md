# Frontier AI Research Map: 2016–2026

## Scope

This document summarizes the major research trajectories, scientists, laboratories, technical ideas, interviews, blogs, papers, and open-source projects related to:

- Next-generation large language models
- Artificial General Intelligence (AGI)
- World models
- Real-world foundation models
- Embodied AI and physical AI
- Vision-Language-Action models
- Spatial intelligence
- Reinforcement learning and experience-based agents

The central trend across the last decade is a shift from models that primarily **predict language** toward systems that can **reason, remember, model environments, plan, act, learn from experience, and operate in the physical world**.

---

## 1. Core Concepts

### Next-generation large language model

A next-generation LLM is increasingly more than a text generator.

The emerging architecture combines:

- Language and multimodal understanding
- Long-context reasoning
- Variable inference-time computation
- Persistent memory
- Tool use
- Computer use
- Agentic planning
- Reinforcement learning
- Interaction with external environments

The likely direction is toward systems that combine LLM capabilities with world models and action policies.

### AGI

Artificial General Intelligence refers to systems with broad general capabilities across many cognitive domains.

There is no universally accepted definition.

Important dimensions include:

- Generality
- Performance
- Autonomy
- Adaptability
- Transfer learning
- Long-horizon planning
- Learning from new experience

### World model

A world model is an internal predictive representation of an environment.

It attempts to model:

- Current state
- Future states
- How actions change the environment
- Cause-and-effect relationships
- Physical dynamics
- Spatial relationships

A sufficiently capable world model allows an agent to simulate possible futures before acting.

### Real-world foundation model

This is an emerging umbrella term rather than a single standardized architecture.

It may refer to:

- World foundation models
- Spatial foundation models
- Vision-Language-Action models
- Robot foundation models
- Physical AI systems

The common goal is to move foundation models from passive understanding toward real-world interaction.

### Vision-Language-Action model

A VLA model receives multimodal observations such as:

- Images
- Video
- Language instructions
- Robot state

It then outputs actions.

Examples include:

- RT-2
- OpenVLA
- π0
- GR00T

---

## 2. Ten-Year Development Trajectory

### 2016

AlphaGo demonstrated the power of deep reinforcement learning combined with search.

Large-scale robotic learning also began to show that physical skills could be learned from very large collections of robot interactions.

This period established two important ideas:

1. Machines could improve through experience.
2. Physical behavior could be learned from data rather than fully programmed.

### 2017

The Transformer architecture was introduced in *Attention Is All You Need*.

This became the foundation of modern large language models.

AlphaZero also demonstrated that an agent could learn complex strategies with greatly reduced dependence on human examples.

### 2018

OpenAI introduced GPT-style unsupervised pre-training.

David Ha and Jürgen Schmidhuber published *World Models*.

The two major research directions that dominate modern AI were now clearly visible:

- Large pretrained sequence models
- Learned predictive models of environments

### 2019

GPT-2 showed strong zero-shot language behavior.

Richard Sutton published *The Bitter Lesson*.

PlaNet and Dreamer advanced learning and planning inside latent world models.

MuZero demonstrated planning using a learned representation of environmental dynamics.

### 2020

Neural scaling laws became a central research topic.

GPT-3 demonstrated strong few-shot learning at very large model scale.

The dominant assumption became that large improvements could be obtained by scaling:

- Parameters
- Data
- Compute

### 2021–2022

DeepMind's Chinchilla work showed that the balance between model size and training data was critical.

Gato demonstrated that a single Transformer could process many task types, including:

- Language
- Images
- Game actions
- Robot control

Yann LeCun proposed an architecture for autonomous machine intelligence centered around predictive world models and Joint Embedding Predictive Architectures.

### 2023

GPT-4 demonstrated advanced multimodal capability.

RT-2 translated vision and language directly into robot actions.

I-JEPA developed representation-space prediction rather than raw pixel reconstruction.

DreamerV3 demonstrated a highly general world-model reinforcement-learning algorithm across many environments.

Voyager used GPT-4 as a continuously learning embodied agent inside Minecraft.

### 2024

Inference-time reasoning became a major scaling axis.

OpenAI o1 demonstrated that allowing models to spend more computation on difficult problems could substantially improve reasoning.

SIMA explored generalist agents operating across multiple 3D virtual environments.

Genie 2 generated interactive, action-controllable worlds.

Physical Intelligence introduced π0.

OpenVLA and Octo made generalist robot foundation-model research more accessible.

Fei-Fei Li publicly emphasized spatial intelligence as a major frontier beyond conventional language models.

### 2025

DeepSeek-R1 provided strong evidence that large-scale reinforcement learning could produce advanced reasoning behavior.

Gemini Robotics extended multimodal foundation models into physical control.

π0.5 focused on open-world robot generalization.

NVIDIA introduced GR00T N1 for humanoid robotics.

NVIDIA Cosmos introduced world foundation models for physical AI.

Genie 3 advanced real-time interactive world generation.

V-JEPA 2 linked video understanding with prediction and planning.

David Silver and Richard Sutton advanced the idea of an **Era of Experience**, in which agents increasingly learn from interaction rather than only human-produced data.

### 2026

The frontier increasingly combines:

- Reasoning models
- Computer-use agents
- Multi-agent systems
- World models
- Simulation
- Robot foundation models
- Persistent memory
- Experience-based learning

The overall research direction is toward integrated cognitive systems rather than isolated language models.

---

## 3. Major Research Camps

## 3.1 Scale + Reasoning + Agents

This direction is associated with organizations such as:

- OpenAI
- Anthropic
- DeepSeek
- Qwen

The original assumption was:

**More data + more parameters + more compute = stronger model**

This was later expanded.

Modern systems also scale:

- Inference-time computation
- Reinforcement learning
- Tool use
- Agentic planning
- Synthetic data
- Multi-agent execution

The key idea is that the Transformer architecture may already contain much of what is needed.

The missing ingredients may mainly be:

- Better training objectives
- Reinforcement learning
- More inference compute
- Memory
- Tools
- Environmental interaction

---

## 3.2 Experience-Based Intelligence

Richard Sutton and David Silver represent one of the most important alternative trajectories.

### Richard Sutton

Sutton's *The Bitter Lesson* argued that AI history repeatedly favors general learning methods that can exploit large amounts of computation rather than systems containing large amounts of manually encoded human knowledge.

This principle strongly anticipated the success of large-scale deep learning.

### David Silver

Silver's research trajectory is especially important:

**AlphaGo → AlphaZero → MuZero → general agents → experience-based intelligence**

This trajectory progressively reduces reliance on explicit human knowledge.

The emerging thesis is that future agents may increasingly create their own useful training data through interaction.

The sequence becomes:

**Human-labeled data → Internet-scale human data → synthetic data → autonomous experience**

This could become one of the most important transitions in post-LLM AI.

---

## 3.3 Yann LeCun and World-Model-Centered Intelligence

Yann LeCun is one of the strongest major critics of an LLM-only route to human-level intelligence.

His argument is not that LLMs are useless.

His argument is that autoregressive language prediction is insufficient as the central mechanism for physical intelligence.

He emphasizes:

- World models
- Memory
- Planning
- Abstract predictive representations
- Hierarchical decision making
- Self-supervised learning

### JEPA

LeCun proposed Joint Embedding Predictive Architecture.

Instead of reconstructing every pixel, JEPA predicts useful abstract representations.

Important projects include:

- I-JEPA
- V-JEPA
- V-JEPA 2
- V-JEPA 2.1

The long-term goal is to create systems that can understand how the world changes and use that understanding for planning and action.

---

## 3.4 World Models: Ha, Schmidhuber, Hafner

The 2018 *World Models* paper by David Ha and Jürgen Schmidhuber is an important historical milestone.

The agent learned a compressed model of its environment and could train inside internally generated simulated experience.

This led into a major research lineage:

**World Models → PlaNet → Dreamer → DreamerV2 → DreamerV3**

Danijar Hafner became one of the central researchers in this line.

Dreamer demonstrated that agents could learn effective behavior by imagining possible future trajectories inside a learned model.

This is highly relevant to:

- Robotics
- Autonomous systems
- Planning
- Simulation
- General agents

---

## 3.5 DeepMind: Planning, Simulation, and General Agents

DeepMind has one of the clearest long-term research trajectories.

### AlphaGo

Combined deep learning, reinforcement learning, and search.

### AlphaZero

Reduced dependence on human gameplay examples.

### MuZero

Learned enough of an environment's dynamics to plan without receiving explicit environment rules.

### Gato

Demonstrated one Transformer processing many modalities and task types.

### SIMA

Extended language-conditioned generalist agents into multiple 3D environments.

### Genie 2 and Genie 3

Moved from acting inside environments toward generating interactive environments themselves.

This creates a possible future training loop:

**Generate environment → train agent → collect experience → improve agent → generate harder environments**

Demis Hassabis increasingly frames AGI as a combination of scaling and algorithmic innovation rather than either alone.

---

## 3.6 Fei-Fei Li and Spatial Intelligence

Fei-Fei Li's research trajectory evolved from computer vision toward spatial intelligence.

The argument is that recognizing objects is insufficient.

An intelligent system must understand:

- 3D geometry
- Spatial relationships
- Object permanence
- Motion
- Physics
- Possible actions
- Consequences of actions

She co-founded World Labs with researchers including Justin Johnson, Christoph Lassner, and Ben Mildenhall.

World Labs develops systems that generate persistent, explorable 3D environments.

The long-term significance is the connection between:

- 3D world generation
- Simulation
- Robotics
- Real-to-sim-to-real training

This could become a major solution to the robotics data shortage.

---

## 3.7 Sergey Levine and Chelsea Finn

Sergey Levine and Chelsea Finn represent a major research lineage in robot learning.

The trajectory includes:

**Robot skill learning → meta-learning → large robot datasets → generalist policies → robot foundation models**

### Large-scale robot learning

Levine's work demonstrated learning physical skills from large datasets of robot interaction.

### MAML

Chelsea Finn, Sergey Levine, and Pieter Abbeel developed Model-Agnostic Meta-Learning.

The goal was to create systems that could rapidly adapt to new tasks.

### Octo

Octo trained a generalist policy across a large collection of robot trajectories.

### Physical Intelligence

Levine, Finn, Karol Hausman, and others formed Physical Intelligence.

Its π-series models combine:

- Vision-language knowledge
- Multi-robot training data
- Continuous action generation

Important systems include:

- π0
- π0.5
- π0.7

This research line is one of the strongest candidates for general-purpose physical intelligence.

---

## 3.8 Jim Fan and NVIDIA GEAR

Jim Fan's trajectory is another important example.

### MineDojo

Minecraft was used as an open-ended embodied learning environment.

### Voyager

Voyager combined:

- GPT-4
- Skill libraries
- Automatic curriculum generation
- Environmental feedback
- Continual learning

### NVIDIA GEAR

The GEAR laboratory focuses on generalist embodied agents.

Its work combines:

- Large language models
- Vision-language models
- World models
- Robotics
- Simulation
- Synthetic data
- Large action models

### GR00T

GR00T targets general-purpose humanoid robot intelligence.

Its architecture combines high-level reasoning with low-level continuous control.

---

## 3.9 NVIDIA Cosmos

Cosmos represents a major attempt to make world models into general infrastructure for physical AI.

Physical systems require two complementary capabilities:

1. A policy that decides what to do.
2. A world model that predicts what may happen.

World foundation models can generate large numbers of simulated situations for:

- Robotics
- Autonomous vehicles
- Industrial systems
- Physical agents

This is particularly important for rare and dangerous scenarios that are expensive to collect in reality.

The convergence is increasingly:

**Generative video + simulation + world modeling + robotics**

---

## 3.10 Ilya Sutskever

Ilya Sutskever helped create the modern scaling paradigm.

His later trajectory is important because he increasingly argues that conventional Internet-scale pre-training will eventually reach limits.

Potential next directions include:

- Reinforcement learning
- Reasoning
- Synthetic data
- Agentic systems
- New learning paradigms
- Superintelligence research

After leaving OpenAI, he founded Safe Superintelligence Inc.

His trajectory is important because one of the major architects of the scaling era now expects another major paradigm transition.

---

## 3.11 Dario Amodei and Anthropic

Dario Amodei represents a more scaling-positive position.

Anthropic generally assumes that current architectures still have substantial capability runway.

The main progression is:

**Scaling laws → frontier models → reasoning → agents → interpretability**

Anthropic also invests heavily in mechanistic interpretability.

The underlying idea is that increasingly powerful systems must also become increasingly understandable and controllable.

---

## 4. The Central Scientific Disagreement

The most important debate is no longer simply whether AGI is possible.

The disagreement is about the architecture required.

### LeCun

LLMs lack important ingredients of intelligence.

Human-level AI requires:

- World models
- Persistent memory
- Hierarchical planning
- Predictive learning

### Scaling-oriented researchers

Current Transformer-based architectures may have far more capability runway than critics assume.

Strong systems may emerge from:

- Scaling
- Reinforcement learning
- Better inference
- Agents
- Tool use
- Synthetic data

### Sutskever

Scaling created the current revolution, but conventional pre-training eventually encounters data limitations.

A new learning regime is likely to follow.

### Sutton and Silver

Agents should increasingly learn through their own experience.

Human-produced training data is only an initial stage.

### Fei-Fei Li

Language alone does not fully represent reality.

Spatial intelligence is required for systems that operate in the physical world.

### Hassabis and DeepMind

The most likely route may combine several approaches:

- Scaling
- New algorithms
- Reinforcement learning
- Planning
- World models
- General agents
- Simulation

---

## 5. Likely Architecture of Future AI Systems

The most plausible next-generation architecture is not simply a larger chatbot.

A future general system may contain:

### Multimodal perception

Continuous understanding of:

- Text
- Images
- Audio
- Video
- Sensors

### Persistent memory

The system retains relevant information across long periods.

### Variable reasoning compute

Simple problems receive little computation.

Difficult problems receive significantly more internal reasoning.

### World model

The system predicts:

- Future states
- Physical consequences
- Other agents
- Environmental changes

### Planning

The system evaluates multiple possible action sequences before execution.

### Tool use

It can interact with:

- Software
- Browsers
- Databases
- APIs
- Operating systems

### Action model

The system produces real actions rather than only language.

### Experience-based learning

The system learns from the outcome of its own behavior.

### Simulation

It can practice inside generated environments before acting in reality.

### Multi-agent coordination

Multiple specialized agents may cooperate on complex objectives.

---

## 6. Why Robotics May Accelerate

Language models benefited from the enormous amount of text available on the Internet.

Robotics lacks an equivalent dataset.

Robots need data containing:

**Observation → state → action → consequence**

Collecting physical robot experience is expensive.

Three approaches may solve this bottleneck.

### Cross-embodiment datasets

Different robots contribute training data to shared models.

Examples include:

- Open X-Embodiment
- Octo
- π-series models

### Human video

Human videos contain large amounts of information about physical activity.

Models can learn useful representations before being transferred to robots.

### World models and simulation

World models can generate large numbers of synthetic environments and situations.

Examples include:

- NVIDIA Cosmos
- Genie
- World Labs

The potential training loop is:

**Reality → digital model → simulated variation → robot training → deployment back into reality**

This may eventually give robotics an equivalent of the Internet-scale data flywheel that transformed language models.

---

## 7. Open-Source Projects Worth Studying

### World Models

Historical foundation for modern neural world-model research.

Key idea:

Train an agent inside an internally learned simulation.

### PlaNet

Learned latent dynamics and planning directly from visual observations.

### DreamerV3

One of the strongest general world-model reinforcement-learning systems.

Important for understanding:

- Latent dynamics
- Imagined rollouts
- Model-based reinforcement learning

### DeepSeek-R1

Important open reasoning-model research.

Demonstrated the power of large-scale reinforcement learning for reasoning.

### Qwen3

Open-weight model family combining:

- Reasoning
- Non-reasoning operation
- Agents
- Tool use

### Voyager

Important example of an LLM-based embodied agent with:

- Skill accumulation
- Environmental feedback
- Automated curriculum
- Continual learning

### OpenVLA

Open Vision-Language-Action model for robotics.

### Octo

Generalist robot policy trained across a large collection of robot trajectories.

### OpenPI / π-series

Physical Intelligence's open robotics research stack.

### V-JEPA 2

Meta's predictive video and world-model research direction.

### NVIDIA Cosmos

World foundation models for physical AI.

### NVIDIA GR00T

Generalist humanoid robot foundation models.

---

## 8. Scientists and Researchers to Follow

The following researchers are especially important for understanding the next phase of AI.

### Demis Hassabis

Focus:

- AGI
- Planning
- Reinforcement learning
- World simulation
- Scientific AI

Trajectory:

**Deep RL → AlphaGo → general agents → world models → AGI systems**

### David Silver

Focus:

- Reinforcement learning
- Search
- Self-play
- Planning
- Experience-based learning

Trajectory:

**AlphaGo → AlphaZero → MuZero → Era of Experience**

### Richard Sutton

Focus:

- Reinforcement learning
- General learning principles
- Experience-based intelligence

Key contribution:

**The Bitter Lesson**

### Yann LeCun

Focus:

- Self-supervised learning
- JEPA
- World models
- Autonomous machine intelligence

Trajectory:

**Computer vision → representation learning → predictive world models**

### Fei-Fei Li

Focus:

- Computer vision
- Spatial intelligence
- 3D world models
- Robotics

Trajectory:

**Image understanding → spatial intelligence → generated 3D worlds**

### Ilya Sutskever

Focus:

- Deep learning
- Scaling
- Superintelligence
- Post-pretraining learning paradigms

### Dario Amodei

Focus:

- Scaling laws
- Frontier models
- Interpretability
- Powerful AI systems

### Danijar Hafner

Focus:

- World models
- Dreamer
- Model-based reinforcement learning

### Sergey Levine

Focus:

- Robot learning
- Generalist robot policies
- Physical Intelligence

### Chelsea Finn

Focus:

- Meta-learning
- Adaptation
- Robot learning
- Generalist physical intelligence

### Jim Fan

Focus:

- Embodied agents
- Open-ended learning
- Humanoid foundation models

### Yuke Zhu

Focus:

- Robotics
- Simulation
- Embodied intelligence

### David Ha

Focus:

- World models
- Generative environments
- Agent learning

### Shane Legg

Focus:

- AGI theory
- General intelligence
- DeepMind

### Jeff Clune

Focus:

- Open-ended learning
- Evolutionary computation
- Continually improving agents

---

## 9. Most Important Research Trajectories

### Language-model trajectory

**Transformer → GPT → scaling laws → instruction tuning → RLHF → reasoning models → tool-using agents → multi-agent systems**

### World-model trajectory

**World Models → PlaNet → Dreamer → DreamerV3 → JEPA → V-JEPA → foundation world models**

### Reinforcement-learning trajectory

**AlphaGo → AlphaZero → MuZero → general agents → experience-based learning**

### Robotics trajectory

**Task-specific robot learning → meta-learning → robot datasets → VLAs → generalist robot foundation models**

### Spatial-intelligence trajectory

**Computer vision → 3D understanding → generated environments → spatial world models → real-to-sim-to-real robotics**

### Physical-AI trajectory

**Simulation → synthetic data → world models → robot policies → autonomous embodied agents**

---

## 10. Expected Direction Toward 2030

The next major foundation model is unlikely to be defined only by parameter count.

Important characteristics are more likely to include:

- Persistent memory
- Long-horizon reasoning
- Variable inference-time computation
- Continuous multimodal perception
- World modeling
- Planning
- Autonomous tool use
- Computer control
- Real-world action
- Self-generated experience
- Synthetic environments
- Continual learning
- Multi-agent coordination

The likely architecture is therefore closer to:

**Perception → memory → world model → reasoning → planning → action → observation → learning**

This loop is more important than any individual model architecture.

---

## 11. Overall Interpretation

The first modern AI wave emphasized **recognition**.

The next emphasized **generation**.

The current frontier emphasizes **reasoning**.

The emerging frontier is:

**Prediction + memory + planning + action + experience**

A useful decade-level progression is:

**2016:** Learn tasks.

**2018:** Learn representations.

**2020:** Scale representations.

**2022:** Generalize across tasks.

**2023:** Combine modalities.

**2024:** Reason and act.

**2025:** Model environments and build generalist agents.

**2026:** Integrate world models, agents, simulation, and physical systems.

The long-term target is not merely a system that knows facts about the world.

It is a system that can:

**Observe the world → build an internal model → imagine alternatives → choose a goal → plan → act → observe the result → learn → repeat**

This is why next-generation LLMs, AGI, world models, real-world foundation models, and embodied AI are increasingly converging into one broader research program.

---

## 12. Priority Reading and Tracking List

For continued research, prioritize the following people and projects.

### Highest-priority researchers

- Demis Hassabis
- David Silver
- Richard Sutton
- Yann LeCun
- Fei-Fei Li
- Ilya Sutskever
- Dario Amodei
- Danijar Hafner
- Sergey Levine
- Chelsea Finn
- Jim Fan
- Yuke Zhu

### Highest-priority projects

- DeepSeek-R1
- Qwen3
- DreamerV3
- V-JEPA 2
- Genie
- NVIDIA Cosmos
- NVIDIA GR00T
- OpenVLA
- Octo
- OpenPI / π0
- Voyager
- World Labs spatial world models

### Highest-priority concepts

- Inference-time scaling
- Reinforcement-learning-based reasoning
- Persistent agent memory
- Experience-based learning
- World-model planning
- Spatial intelligence
- Vision-Language-Action models
- Generalist robot policies
- Synthetic training environments
- Real-to-sim-to-real learning
- Open-ended learning
- Multi-agent systems

---

## Final Summary

The strongest evidence across the last decade suggests that the future of advanced AI will not be determined by one isolated idea.

The field is converging toward systems that combine:

**Large-scale pretrained models + reasoning + reinforcement learning + memory + world models + planning + tools + simulation + real-world action + continual experience**

The central scientific question is therefore no longer whether large language models will simply become larger.

The key question is:

**How will foundation models be transformed from systems that predict information into systems that understand, simulate, decide, act, and continually learn inside the world?**

That is the research frontier connecting next-generation large models, AGI, world models, and real-world foundation models.
