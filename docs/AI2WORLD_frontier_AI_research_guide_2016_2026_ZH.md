<!-- markdownlint-disable MD013 MD024 MD060 -->

# AI2WORLD 前沿 AI 调研指南（2016-2026）

> 最后核验：2026-08-31  
> 基础材料：[AI2WORLD_frontier_AI_research_2016_2026.md](AI2WORLD_frontier_AI_research_2016_2026.md)  
> 目标：把“知道一些名字和项目”变成可以执行、可以交叉验证、可以服务 AI2WORLD 技术决策的研究流程。

## 0. 先读结论

原文抓住了一个高价值主线：前沿系统正在从“离线预测内容”转向“感知、记忆、预测、规划、行动、从结果中继续学习”的闭环。但不能把所有冠以 `world model` 的工作视为同一技术路线，也不能把机构演示当成可复现实证。

对 AI2WORLD 最重要的结论有四条：

1. **保留解析物理基线。** 视频生成器、JEPA 和潜空间动力学模型都不能替代接触约束、运动学和独立物理求解器。
2. **优先研究对象中心的状态与关系。** 接触图、刚体状态、SE(3) 等变性和动作条件转移，比纯像素预测更接近机械世界模型。
3. **分开验证四种能力。** 几何感知、瞬时可动性、有限时域动力学、逆向结构设计需要不同指标，不能用一项视觉演示代替。
4. **研究每个派系时必须加入反证。** 至少同时阅读一篇纲领、一个实证系统、一个开放实现和一个失败/批评来源。

### 证据等级

| 等级 | 可接受证据 | 可以得出什么结论 |
|---|---|---|
| A | 同行评审论文 + 开放代码/数据 + 可复现实验 | 方法在明确条件下成立 |
| B | arXiv 技术报告 + 官方代码/权重 | 方法值得复现，结论仍需独立验证 |
| C | 官方博客、产品页、演示视频 | 机构确实做了该声明或演示，不能推断普适能力 |
| D | 采访、演讲、预测 | 代表研究者立场，不是技术证据 |

本文的“官方”指作者、实验室、会议、论文出版方或项目仓库的一手来源。采访用于理解立场，技术判断仍以论文和可运行代码为准。

## 1. 对原文的交叉核验与纠偏

| 原文主题 | 核验结果 | 调研时的正确处理 |
|---|---|---|
| `world model` 是统一路线 | **需要拆分** | 至少区分：潜空间控制模型（Dreamer）、表征预测（JEPA）、生成式交互环境（Genie/Cosmos/World Labs）和显式物理模拟器（MuJoCo/Warp） |
| MuZero 属于 2019 | **部分正确** | [预印本](https://arxiv.org/abs/1911.08265)发表于 2019，[Nature 论文](https://www.nature.com/articles/s41586-020-03051-4)发表于 2020 |
| o1 证明推理时扩展规律 | **官方结果，开放性有限** | [OpenAI 官方说明](https://openai.com/index/learning-to-reason-with-llms/)可证明其声明；缺少完整训练代码、数据和同行评审，不能作为唯一依据 |
| DeepSeek-R1 证明 RL 可诱导推理 | **较强的开放证据** | 同读[技术报告](https://arxiv.org/abs/2501.12948)和[官方仓库](https://github.com/deepseek-ai/DeepSeek-R1)，区分 R1-Zero、R1 和蒸馏模型 |
| V-JEPA 2.1 只是未来项目 | **已出现论文与代码** | 读[论文](https://arxiv.org/abs/2603.14482)和[官方仓库](https://github.com/facebookresearch/vjepa2)；仓库部分说明仍可能滞后于论文 |
| Physical Intelligence 已有 π0.7 | **未在官方研究页、论文或 openpi 中核实** | 暂时移出可靠清单；以官方公开的 [π0](https://www.physicalintelligence.company/blog/pi0)、[π0-FAST](https://www.physicalintelligence.company/research/fast)、[π0.5](https://www.physicalintelligence.company/blog/pi05)和[openpi](https://github.com/Physical-Intelligence/openpi)为准 |
| NVIDIA Cosmos/GR00T 是单个模型 | **已经演化为模型家族与平台** | 追踪[Cosmos 官方仓库](https://github.com/NVIDIA/cosmos)和[Isaac GR00T 官方仓库](https://github.com/NVIDIA/Isaac-GR00T)的版本与模型卡，不只读首发新闻 |
| Genie、World Labs 可直接复现 | **不成立** | 它们当前主要是 C 级官方演示/产品证据；没有开放训练栈时，不应与 Dreamer、OpenVLA 等开放系统并列为“可复现项目” |
| 视频世界模型可用于工业级机械预测 | **尚无充分证据** | 视频逼真度不等于接触正确性、能量一致性、长时域稳定性或 CAD 公差精度；必须由解析约束和物理求解器独立验收 |

## 2. 派系总图

| 编号 | 派系/路线 | 核心命题 | 关键人物 | AI2WORLD 优先级 |
|---|---|---|---|---|
| A | 规模化 + 推理 + Agent | Transformer 仍有较大能力空间，RL、推理时计算、工具和记忆可继续扩展 | Ilya Sutskever、Dario Amodei、DeepSeek/Qwen 团队 | P1：Agent 外层与推理训练 |
| B | 经验学习 | 智能体应通过持续、可验证的环境交互产生训练信号 | Richard Sutton、David Silver | P0：闭环实验方法 |
| C | JEPA/表征世界模型 | 在抽象表征空间预测比逐像素重建更适合智能 | Yann LeCun、Saining Xie、Mahmoud Assran | P1：视觉/状态表征 |
| D | 潜空间控制世界模型 | 学习动力学并在“想象轨迹”中训练或规划 | David Ha、Jürgen Schmidhuber、Danijar Hafner | P0：动作条件状态转移 |
| E | DeepMind 规划与生成环境 | 搜索、学习模型、通才 Agent 和生成环境将形成训练闭环 | Demis Hassabis、David Silver、Genie/SIMA 团队 | P1 |
| F | 空间智能/3D 基础模型 | 语言与 2D 识别不足，智能需要几何、持续空间和可行动性 | Fei-Fei Li、Justin Johnson、Ben Mildenhall | P0：几何感知接口 |
| G | 机器人基础模型/VLA | 跨机器人数据和视觉语言先验可形成通用动作策略 | Sergey Levine、Chelsea Finn、Karol Hausman | P0：动作表示与数据结构 |
| H | Physical AI 基础设施 | 仿真、合成数据、世界生成和机器人策略组成数据飞轮 | Jim Fan、Yuke Zhu、NVIDIA GEAR/Cosmos 团队 | P1：仿真与数据生成 |
| I | 开放式学习 | 自动生成环境、任务和算法可持续提高复杂度 | Jeff Clune、Kenneth Stanley、Joel Lehman | P2：后续自动课程 |
| J | 反证与能力测量 | 规模和基准分数不等于组合泛化、因果理解或物理可靠性 | François Chollet、Gary Marcus、Judea Pearl、Melanie Mitchell | P0：防止错误结论 |
| K | 机械世界模型桥接路线 | 显式几何/接触 + 等变学习 + 可微或高可信仿真才接近工业机械问题 | Emanuel Todorov、Peter Battaglia、Alvaro Sanchez-Gonzalez 等 | **P0：项目主线** |

---

## 3. 分派系调研卡

## A. 规模化、推理与 Agent

### 要回答的问题

- 能力提升来自预训练规模、后训练 RL、推理时计算，还是工具与脚手架？
- 模型是在学习可迁移算法，还是记忆/搜索训练分布中的模式？
- 开放权重是否同时开放了数据、训练代码和评测，还是只有推理权重？

### 先了解谁

1. **Ilya Sutskever**：从深度学习规模化的奠基者，到强调“研究时代/新学习范式”。入口：[SSI](https://ssi.inc/)；[Dwarkesh 访谈](https://www.youtube.com/watch?v=aR20FWCCjAs)。
2. **Dario Amodei / Jared Kaplan**：规模规律、能力预测、可解释性和风险治理。入口：[Dario 个人文章](https://www.darioamodei.com/)；[Dario 长访谈](https://www.youtube.com/watch?v=n1E9IZfvGMA)。
3. **DeepSeek 与 Qwen 技术团队**：用开放技术报告和权重检验“推理 + Agent”主张，不只听闭源实验室预测。
4. **Andrej Karpathy**：工程视角的 LLM 结构与训练流程；[Intro to Large Language Models](https://www.youtube.com/watch?v=zjkBMFhNj_g)。

### 必读文章、论文与代码

- [Attention Is All You Need](https://arxiv.org/abs/1706.03762)：Transformer 起点。
- [Scaling Laws for Neural Language Models](https://arxiv.org/abs/2001.08361)：早期规模规律。
- [Training Compute-Optimal Large Language Models（Chinchilla）](https://arxiv.org/abs/2203.15556)：参数与数据配比修正。
- [Learning to Reason with LLMs（o1 官方说明）](https://openai.com/index/learning-to-reason-with-llms/)：C 级来源，理解推理时计算主张。
- [DeepSeek-R1 论文](https://arxiv.org/abs/2501.12948)与[代码/权重](https://github.com/deepseek-ai/DeepSeek-R1)：开放的 RL 推理案例。
- [Qwen3 技术报告](https://arxiv.org/abs/2505.09388)、[官方博客](https://qwenlm.github.io/blog/qwen3/)与[仓库](https://github.com/QwenLM/Qwen3)：思考/非思考模式与工具调用。
- [Scaling Monosemanticity](https://transformer-circuits.pub/2024/scaling-monosemanticity/)：Anthropic 的可解释性实证。
- [Machines of Loving Grace](https://www.darioamodei.com/essay/machines-of-loving-grace)：D 级未来判断，应与实证资料分开阅读。

### 论坛与跟踪入口

- [NeurIPS](https://neurips.cc/)、[ICLR/OpenReview](https://openreview.net/group?id=ICLR.cc)、[ICML](https://icml.cc/)：重点检索 `reasoning`, `test-time compute`, `process reward`, `agent evaluation`。
- [Anthropic Research](https://www.anthropic.com/research)、[Qwen Blog](https://qwenlm.github.io/blog/)、[DeepSeek GitHub](https://github.com/deepseek-ai)：以技术报告和变更记录为准。

### AI2WORLD 的取舍

LLM 更适合做实验编排、代码生成、失败诊断和目标分解，不应直接充当机械动力学真值。先让 Agent 调用 Mobility Oracle、MuJoCo 和评测脚本，再研究端到端替代。

## B. Sutton/Silver：经验学习

### 要回答的问题

- 环境能否给出高频、低歧义、不可投机的奖励？
- 长期经验如何进入模型参数、外部记忆和价值函数？
- 自生成经验是否真的超越人类数据，还是仍依赖强大的预训练先验？

### 先了解谁

1. **Richard Sutton**：先读纲领，再读教材；[个人主页](http://incompleteideas.net/)。
2. **David Silver**：沿 AlphaGo → AlphaZero → MuZero → Era of Experience 阅读；[课程主页](https://www.davidsilver.uk/teaching/)。
3. **Demis Hassabis**：理解 DeepMind 如何把搜索、RL 和通才模型放在同一长期路线中。
4. **Danijar Hafner**：用 Dreamer 检验“经验 + 世界模型”能否形成可运行算法。

### 必看访谈/演讲

- Richard Sutton：[The Bitter Lesson 立场长访谈](https://www.youtube.com/watch?v=21EYKqUsPfg)。
- David Silver：[Is human data enough?](https://www.youtube.com/watch?v=zzXyPGEtseI)，Google DeepMind 官方频道。
- David Silver：[The Era of Experience](https://www.youtube.com/watch?v=92HsCY8kL50)，Isaac Newton Institute 讲座。

### 必读文章、论文与代码

- [The Bitter Lesson](http://www.incompleteideas.net/IncIdeas/BitterLesson.html)：纲领文章。
- [Reinforcement Learning: An Introduction](http://incompleteideas.net/book/the-book-2nd.html)：价值、模型、规划和探索的共同语言。
- [The Era of Experience](https://deepmind.google/research/publications/231971/)与[论文原文](https://storage.googleapis.com/deepmind-media/Era-of-Experience%20/The%20Era%20of%20Experience%20Paper.pdf)：纲领，不是完成的算法。
- [AlphaGo](https://www.nature.com/articles/nature16961)、[AlphaZero](https://www.science.org/doi/10.1126/science.aar6404)、[MuZero](https://www.nature.com/articles/s41586-020-03051-4)：逐步减少显式人类知识的实证链。
- [Acme](https://github.com/google-deepmind/acme)：RL 组件与 Agent 实验框架。
- [Mctx](https://github.com/google-deepmind/mctx)：JAX 蒙特卡洛树搜索实现。
- [DeepMind Research](https://github.com/google-deepmind/deepmind-research)：论文代码集合；先核对具体子目录是否仍维护。

### 反证问题

- “经验”由谁设计任务、动作空间和奖励？奖励设计是否只是把人类知识换了位置？
- 在现实机器人上，经验成本和安全约束是否抵消了自主学习优势？
- 是否与没有世界模型/没有持续记忆的强基线公平比较？

### AI2WORLD 的取舍

这一路线最值得继承的是**评价闭环**：Agent 的每次材料编辑必须由独立几何/物理系统给奖励。当前 M0 的 Mobility Oracle 正是可计算奖励源，而不是“旧方法包袱”。

## C. LeCun/JEPA：表征世界模型

### 要回答的问题

- 预测抽象表征是否保留了接触、质量、摩擦等控制所需信息？
- 模型学到的是动作条件因果转移，还是视频中的相关性？
- JEPA 的规划结果是否跨对象、视角和机器人本体泛化？

### 先了解谁

1. **Yann LeCun**：纲领与系统架构；[个人主页](http://yann.lecun.com/)。
2. **Saining Xie、Mahmoud Assran、Adrien Bardes、Quentin Garrido**：沿 I-JEPA、V-JEPA、V-JEPA 2 的论文作者追踪实证，而非只看 LeCun 的演讲。
3. **François Chollet / Gary Marcus**：作为不同方向的批评者，防止把“反 LLM”误当成“JEPA 已被证明”。

### 必看访谈/论坛

- [Yann LeCun: World Models](https://www.youtube.com/watch?v=72Xj8k5WQX4)，ETH Computer Vision and Geometry Group。
- [Self-Supervised Learning, JEPA, World Models](https://www.youtube.com/watch?v=yUmDRxV0krg)，Harvard CMSA。
- [A Path Towards Autonomous Machine Intelligence - OpenReview 论坛](https://openreview.net/forum?id=BZ5a1r-kVsf)：同时读正文和公开讨论。

### 必读论文与代码

- [A Path Towards Autonomous Machine Intelligence](https://openreview.net/forum?id=BZ5a1r-kVsf)：架构纲领，证据等级 D/B 之间，不能当成完成系统。
- [I-JEPA](https://arxiv.org/abs/2301.08243)与[官方代码（已归档）](https://github.com/facebookresearch/ijepa)。
- [V-JEPA](https://arxiv.org/abs/2404.08471)与[统一 JEPA 仓库](https://github.com/facebookresearch/jepa)。
- [V-JEPA 2](https://arxiv.org/abs/2506.09985)、[Meta 官方文章](https://ai.meta.com/blog/v-jepa-2-world-model-benchmarks/)与[代码](https://github.com/facebookresearch/vjepa2)。
- [V-JEPA 2.1](https://arxiv.org/abs/2603.14482)：重点检查密集特征是否改善机械边界和跨帧对应，而不只看分类指标。

### AI2WORLD 的取舍

JEPA 适合作为未来的视觉/体素编码器候选，但 AI2WORLD 需要在其潜变量上加三类探针：可动子空间、接触状态和动作后状态。若这些变量不能被稳定线性/小模型解码，就不能声称其学到了可用于机械控制的世界模型。

## D. Ha/Schmidhuber/Hafner：潜空间控制世界模型

### 要回答的问题

- 学习的转移模型在长时域是否累积漂移？
- 想象轨迹能否正确覆盖接触切换和不连续事件？
- 控制性能来自模型质量、策略优化，还是环境较简单？

### 先了解谁

1. **David Ha / Jürgen Schmidhuber**：2018 World Models 的历史起点；[项目页](https://worldmodels.github.io/)。
2. **Danijar Hafner**：PlaNet → Dreamer → DreamerV2 → DreamerV3 的连续作者；[个人主页](https://danijar.com/)。
3. **Timothy Lillicrap 与 DeepMind 控制团队**：了解视觉控制与模型式 RL 的评测传统。

### 必看演讲

- David Ha：[Recurrent World Models Facilitate Policy Evolution](https://www.youtube.com/watch?v=HzA8LRqhujk)。
- Danijar Hafner：[Mastering Atari with Discrete World Models](https://www.youtube.com/watch?v=_e3BKzK6xD0)。

### 必读论文与代码

- [World Models 论文](https://arxiv.org/abs/1803.10122)、[项目页](https://worldmodels.github.io/)与[实验代码](https://github.com/hardmaru/WorldModelsExperiments)。
- [PlaNet](https://arxiv.org/abs/1811.04551)与[官方代码（已归档）](https://github.com/google-research/planet)。
- [DreamerV3](https://arxiv.org/abs/2301.04104)与[官方代码](https://github.com/danijar/dreamerv3)。
- 论坛：优先在 [ICLR/OpenReview](https://openreview.net/group?id=ICLR.cc) 和 [ICML/PMLR](https://proceedings.mlr.press/)检索 Dreamer、model-based RL、latent dynamics 的评审与后续工作。

### AI2WORLD 的取舍

Dreamer 路线最接近“动作条件潜空间转移”，但机械接触是非光滑的。复现时应把自由空间运动、首次接触、持续接触、脱离接触四类片段分别报告，不接受只有平均回报的结果。

## E. DeepMind：规划、通才 Agent 与生成环境

### 要回答的问题

- 学习到的“足以规划的模型”与完整物理模型之间边界在哪里？
- 通才模型的正迁移是否稳定，是否也存在任务间干扰？
- 生成环境能否提供有效课程，还是只提供视觉多样性？

### 先了解谁与哪场访谈

- **Demis Hassabis**：[The future of intelligence](https://www.youtube.com/watch?v=PqVbypvxDto)，Google DeepMind 官方访谈。
- **David Silver**：连接 Alpha 系列、MuZero 和经验学习。
- **SIMA/Genie 作者团队**：按论文作者而不是品牌名追踪后续工作。
- 长期入口：[Google DeepMind Podcast](https://deepmind.google/discover/the-podcast/)。

### 必读论文、文章与开放组件

- [AlphaGo](https://www.nature.com/articles/nature16961)、[AlphaZero](https://arxiv.org/abs/1712.01815)、[MuZero](https://arxiv.org/abs/1911.08265)。
- [Gato: A Generalist Agent](https://arxiv.org/abs/2205.06175)与[官方介绍](https://deepmind.google/discover/blog/a-generalist-agent/)。
- [SIMA 官方介绍](https://deepmind.google/discover/blog/sima-generalist-ai-agent-for-3d-virtual-environments/)：主要是 C 级材料。
- [Genie 论文](https://arxiv.org/abs/2402.15391)、[Genie 2](https://deepmind.google/discover/blog/genie-2-a-large-scale-foundation-world-model/)与[Genie 3](https://deepmind.google/discover/blog/genie-3-a-new-frontier-for-world-models/)：区分论文证据与演示证据。
- 可复现基础设施：[Acme](https://github.com/google-deepmind/acme)、[Mctx](https://github.com/google-deepmind/mctx)、[dm_control](https://github.com/google-deepmind/dm_control)、[MuJoCo](https://github.com/google-deepmind/mujoco)。

### AI2WORLD 的取舍

借鉴“模型 + 搜索 + 环境反馈”的组合，不追求复制 Genie。对当前项目更实际的环路是：参数化机械场景生成 → Oracle/MuJoCo 评估 → 模型预测 → 搜索结构编辑 → 独立复验。

## F. Fei-Fei Li/World Labs：空间智能与 3D 基础模型

### 要回答的问题

- 模型能否从图像恢复尺度一致的几何、遮挡关系和持久对象？
- “可探索 3D 世界”是几何可编辑资产、神经渲染场，还是只在有限视角内可信？
- 3D 重建精度能否支持接触判断和制造公差？

### 先了解谁

1. **Fei-Fei Li**：从 ImageNet 到空间智能；[Stanford HAI 主页](https://hai.stanford.edu/people/fei-fei-li)。
2. **Justin Johnson**：视觉推理、生成与 World Labs。
3. **Ben Mildenhall**：NeRF 与连续场景表示；[NeRF 代码](https://github.com/bmild/nerf)。
4. **Christoph Lassner**：3D 人体/场景与生成式空间系统。
5. **Jiajun Wu**：物理理解、3D 场景和机器人学习，作为连接 Stanford 空间智能与机械推理的人物。

### 必看演讲、文章与论坛

- Fei-Fei Li：[With Spatial Intelligence, AI Will Understand the Real World](https://www.youtube.com/watch?v=y8NtMZ7VGmU)，TED 原始演讲。
- [World Labs Blog](https://www.worldlabs.ai/blog)：公司一手发布，默认 C 级，检查是否有论文、数据和代码支持。
- 论坛：[CVPR Open Access](https://openaccess.thecvf.com/menu)、[3DV](https://3dvconf.github.io/)、[SIGGRAPH](https://www.siggraph.org/)。

### 必读论文与代码

- [ImageNet: A Large-Scale Hierarchical Image Database](https://www.image-net.org/static_files/papers/imagenet_cvpr09.pdf)：理解大规模视觉数据路线的起点。
- [NeRF](https://arxiv.org/abs/2003.08934)与[代码](https://github.com/bmild/nerf)：区分新视角合成与显式、可制造几何。
- [DUSt3R](https://arxiv.org/abs/2312.14132)与[代码](https://github.com/naver/dust3r)：多视图几何重建。
- [VGGT](https://arxiv.org/abs/2503.11651)与[代码](https://github.com/facebookresearch/vggt)：前馈式几何预测。
- [VGGT-Omega](https://arxiv.org/abs/2605.15195)与[代码](https://github.com/facebookresearch/vggt-omega)：2026 后续；注意权重访问条件和许可。
- [Habitat-Lab](https://github.com/facebookresearch/habitat-lab)、[AI2-THOR](https://github.com/allenai/ai2thor)：可运行的空间/交互环境，不能替代精确 CAD 仿真。

### AI2WORLD 的取舍

该路线适合解决“从观测得到几何与对象”的前端问题。输出进入机械模型前必须转换成带尺度、不确定度、刚体归属和接触候选的结构化表示；渲染效果不能作为几何精度指标。

## G. Levine/Finn/Physical Intelligence：机器人基础模型与 VLA

### 要回答的问题

- 跨机器人数据如何统一动作空间、坐标系、频率和传感器？
- 视觉语言预训练究竟改善语义理解，还是也改善精细接触控制？
- 新本体适配需要多少数据，失败是否集中在精密装配和长时序任务？

### 先了解谁

1. **Sergey Levine**：[Berkeley EECS 主页](https://eecs.berkeley.edu/people/sergey-levine/)；[机器人深度学习讲座](https://www.youtube.com/watch?v=l45JotuuEFQ)。
2. **Chelsea Finn**：[Stanford 主页](https://ai.stanford.edu/~cbfinn/)；[Meta-learning 演讲](https://www.youtube.com/watch?v=1QgXQRGj2vE)。
3. **Karol Hausman、Brian Ichter、Mohan Kumar Srirama**：追踪 RT-X、π 系列与跨本体数据。
4. **OpenVLA/Octo 作者团队**：开放实现通常比公司演示更适合第一轮复现。

### 必读论文、博客与代码

- [MAML](https://arxiv.org/abs/1703.03400)：快速适应的经典起点。
- [RT-2](https://arxiv.org/abs/2307.15818)与[官方介绍](https://deepmind.google/discover/blog/rt-2-new-model-translates-vision-and-language-into-action/)。
- [Open X-Embodiment](https://arxiv.org/abs/2310.08864)与[数据/代码](https://github.com/google-deepmind/open_x_embodiment)。
- [Octo](https://arxiv.org/abs/2405.12213)、[项目页](https://octo-models.github.io/)与[代码](https://github.com/octo-models/octo)。
- [OpenVLA](https://arxiv.org/abs/2406.09246)、[项目页](https://openvla.github.io/)与[代码](https://github.com/openvla/openvla)。
- [π0](https://arxiv.org/abs/2410.24164)、[π0.5](https://arxiv.org/abs/2504.16054)与[openpi](https://github.com/Physical-Intelligence/openpi)。
- [LeRobot](https://github.com/huggingface/lerobot)：数据格式、训练与硬件接口的开放生态。
- 论坛：[CoRL](https://www.corl.org/)、[Robotics: Science and Systems](https://roboticsconference.org/)、[ICRA](https://www.ieee-ras.org/conferences-workshops/fully-sponsored/icra)。

### 反证问题

- 报告真实机器人成功率和失败类型，而不只看精选视频。
- 检查是否与同本体、同数据量的非 VLA 基线比较。
- 精密插入、卡滞、接触切换是否进入测试集；动作频率与延迟是否公开。

### AI2WORLD 的取舍

优先借鉴其**数据 schema、动作分块、跨本体归一化和评测方法**。AI2WORLD 当前不需要训练大 VLA；先把 `[几何状态, 外力/动作] -> [下一状态, 接触变化]` 做成小而可证伪的数据集。

## H. Jim Fan/NVIDIA：开放式具身 Agent 与 Physical AI 平台

### 要回答的问题

- LLM 生成的技能程序是否真正从环境反馈中学习，还是主要调用预训练知识？
- Cosmos 生成的数据是否保持动作条件、接触和动力学一致性？
- GR00T 的开放范围包括权重、训练代码、数据配方和商用许可中的哪些部分？

### 先了解谁与哪场访谈

- **Jim Fan**：[个人主页](https://jimfan.me/)、[NVIDIA GEAR](https://research.nvidia.com/labs/gear/)、[The Physical Turing Test](https://www.youtube.com/watch?v=_2NijXqBESI)。
- **Yuke Zhu**：[个人主页](https://www.cs.utexas.edu/~yukez/)，重点看仿真、机器人学习与跨环境泛化。
- **Dieter Fox、Jan Kautz**：机器人感知与 NVIDIA Research 的长期技术脉络。

### 必读论文、官网与代码

- [MineDojo](https://arxiv.org/abs/2206.08853)、[项目页](https://minedojo.org/)与[代码](https://github.com/MineDojo/MineDojo)。
- [Voyager](https://arxiv.org/abs/2305.16291)、[项目页](https://voyager.minedojo.org/)与[代码](https://github.com/MineDojo/Voyager)。
- [Cosmos WFM 技术报告](https://arxiv.org/abs/2501.03575)、[当前官方仓库](https://github.com/NVIDIA/cosmos)与[模型集合](https://huggingface.co/collections/nvidia/cosmos3)。
- [Cosmos 3 技术报告](https://research.nvidia.com/labs/cosmos-lab/cosmos3/technical-report.pdf)：2026 当前家族，需单独检查许可证与各模型输入输出定义。
- [GR00T N1 论文](https://arxiv.org/abs/2503.14734)、[Isaac GR00T 代码](https://github.com/NVIDIA/Isaac-GR00T)与[开发者页](https://developer.nvidia.com/isaac/gr00t)。
- 论坛：[NVIDIA GTC](https://www.nvidia.com/gtc/)、CoRL、ICRA；演讲后回到论文和仓库确认可用范围。

### AI2WORLD 的取舍

Cosmos 可用于未来的视觉场景扩增或异常情形生成，但所有合成轨迹必须重新通过 MuJoCo/解析约束筛选。高保真视频不能成为力学标签来源。

## I. Clune/Stanley/Lehman：开放式学习与自动课程

### 要回答的问题

- 环境复杂度是否真的持续上升，还是只产生无目标多样性？
- 迁移、课程和新颖性搜索能否产生可复用机械技能？
- 自动生成的任务如何维持可解、可验证和与现实有关？

### 先了解谁与哪场演讲

- **Jeff Clune**：[个人主页](https://www.jeffclune.com/)；[AI-generating Algorithms 研究演讲](https://www.youtube.com/watch?v=W-ObbKdCOhk)。
- **Kenneth Stanley、Joel Lehman**：Novelty Search、POET 和“目标可能阻碍发现”的研究线。
- **David Ha**：连接进化、生成模型和世界模型。

### 必读论文与代码

- [Novelty Search](https://direct.mit.edu/evco/article/19/2/189/964/Abandoning-Objectives-Evolution-through-the)：从目标优化转向行为新颖性。
- [POET](https://arxiv.org/abs/1901.01753)与[代码](https://github.com/uber-research/poet)：环境与解法共同进化。
- [AI-GAs](https://arxiv.org/abs/1905.10985)：自动生成架构、环境和学习算法的纲领。
- [pyribs](https://github.com/icaros-usc/pyribs)：Quality-Diversity 实验工具。
- 论坛：[GECCO](https://gecco-2026.sigevo.org/)、[ALIFE](https://alife.org/conference/)；注意论文中的长期运行成本和复现规模。

### AI2WORLD 的取舍

放在 M1 以后：当单场景预测和逆向编辑已可靠，再让系统自动生成逐渐变难的装配体。当前更重要的是可解释的参数化场景族，而不是无限环境生成。

## J. 反证组：抽象、因果与能力测量

这一组不是单一架构派系，而是研究其他派系时必须携带的“压力测试组”。

### 先了解谁

- **François Chollet**：能力应按适应新任务所需的先验和经验效率衡量。
- **Gary Marcus / Ernest Davis**：组合泛化、符号操作、因果和可靠性批评。
- **Judea Pearl**：区分相关、干预与反事实。
- **Melanie Mitchell**：抽象、类比和基准脆弱性。
- **Brenden Lake、Tom Griffiths、Josh Tenenbaum**：人类式概念学习与组成性。

### 必读论文、文章与代码

- [On the Measure of Intelligence](https://arxiv.org/abs/1911.01547)。
- [ARC-AGI 原始仓库](https://github.com/fchollet/ARC-AGI)与[ARC-AGI-2](https://github.com/arcprize/ARC-AGI-2)。
- [Deep Learning: A Critical Appraisal](https://arxiv.org/abs/1801.00631)。
- [Building Machines That Learn and Think Like People](https://arxiv.org/abs/1604.00289)。
- [The Seven Tools of Causal Inference](https://cacm.acm.org/research/the-seven-tools-of-causal-inference-with-reflections-on-machine-learning/)。
- 论坛：[ARC Prize](https://arcprize.org/)、[Santa Fe Institute](https://www.santafe.edu/)、AAAI/NeurIPS 的 benchmark 与 causality workshop。

### 对所有派系统一追问

1. 训练和测试是否共享模板、资产、生成器或语言描述？
2. 换坐标系、尺度、外观、对象数量后是否仍成立？
3. 模型能否回答干预问题：“如果移除这个接触面会怎样？”
4. 失败是否可被检测，还是模型会高置信输出不可能状态？
5. 指标是否度量目标能力，而非数据集捷径？

## K. AI2WORLD 主线：机械世界模型桥接路线

这是比“再追一个通用世界模型新闻”更值得投入的路线。

### 要研究谁

1. **Emanuel Todorov**：MuJoCo、接触动力学与控制。
2. **Peter Battaglia、Alvaro Sanchez-Gonzalez、Tobias Pfaff**：关系网络、Graph Network Simulator、MeshGraphNets。
3. **Yuanming Hu**：可微物理与 Taichi。
4. **Max Welling、Victor Garcia Satorras、Taco Cohen 等**：几何深度学习与等变模型。
5. **Sergey Levine、Jiajun Wu、Dieter Fox**：把视觉、对象关系、物理与机器人动作连接起来。

### 必读论文

- [MuJoCo: A Physics Engine for Model-Based Control](https://homes.cs.washington.edu/~todorov/papers/TodorovIROS12.pdf)：理解接触求解与控制基线。
- [Interaction Networks](https://arxiv.org/abs/1612.00222)：对象与关系作为可学习动力学单元。
- [Graph Networks as Learnable Physics Engines](https://arxiv.org/abs/1806.01242)：图网络推断和控制。
- [Learning to Simulate Complex Physics with Graph Networks](https://arxiv.org/abs/2002.09405)：长时 rollout、噪声训练和物理图建模。
- [MeshGraphNets](https://arxiv.org/abs/2010.03409)：网格上的学习仿真。
- [E(n)-Equivariant Graph Neural Networks](https://arxiv.org/abs/2102.09844)：坐标变换一致性的模型工具。
- [DiffTaichi](https://arxiv.org/abs/1910.00935)：可微仿真和逆向设计。

### 必跑代码库

| 仓库 | 用途 | AI2WORLD 建议 |
|---|---|---|
| [google-deepmind/mujoco](https://github.com/google-deepmind/mujoco) | 高可信刚体/接触仿真 | 作为有限时域动力学真值与验收器 |
| [google-deepmind/dm_control](https://github.com/google-deepmind/dm_control) | 控制任务与环境封装 | 学习标准化环境/观测/动作接口 |
| [google-deepmind/mujoco_mpc](https://github.com/google-deepmind/mujoco_mpc) | 模型预测控制 | M1 后比较“模型预测 + 搜索” |
| [google/brax](https://github.com/google/brax) | JAX 并行仿真 | 需要大规模轨迹时再评估接触精度 |
| [NVIDIA/warp](https://github.com/NVIDIA/warp) | GPU 物理与可微计算工具 | 合成大批场景和自定义 kernel 候选 |
| [Genesis](https://github.com/Genesis-Embodied-AI/genesis-world) | 生成/机器人仿真平台 | 先做与 MuJoCo 的交叉求解器对照 |
| [DeepMind learning_to_simulate](https://github.com/google-deepmind/deepmind-research/tree/master/learning_to_simulate) | Graph Network Simulator 实现 | 学习 contact graph/粒子图训练方法 |
| [DeepMind meshgraphnets](https://github.com/google-deepmind/deepmind-research/tree/master/meshgraphnets) | 网格学习仿真 | 后续连续体/柔性体，不是 M0 必需 |
| [e3nn](https://github.com/e3nn/e3nn) | E(3) 等变神经网络 | 对比数据增强与结构等变性 |
| [DiffTaichi](https://github.com/taichi-dev/difftaichi) | 可微物理示例 | 研究结构参数逆向优化 |
| [Open3D](https://github.com/isl-org/Open3D) | 点云、网格与 3D 数据处理 | 未来从观测到接触候选的工具层 |

### 最小实验矩阵

| 能力 | 输入 | 输出 | 必须通过的反事实测试 |
|---|---|---|---|
| 瞬时可动性 | 接触点、法向、刚体归属 | 6D twist 子空间 | 整体旋转后子空间同步旋转 |
| 接触识别 | 体素/SDF/点云 | 接触点、法向、不确定度 | 改间隙后接触应消失 |
| 单步动力学 | 状态、质量、摩擦、外力 | 下一状态 | 同几何不同质量/摩擦必须不同 |
| 长时 rollout | 初态、动作序列 | 状态轨迹、接触事件 | 首次接触与脱离接触分别计分 |
| 逆向设计 | 目标运动 + 可编辑材料区域 | 局部结构修改 | 独立求解器验证且限制编辑量 |

### 判断是否达到“世界模型”的最低门槛

- 不是只拟合已有场景，而是在未见几何、旋转和参数区间上预测。
- 能表达动作造成的状态变化，而非只做静态分类。
- rollout 误差、约束违反和能量/穿透指标随时间公开。
- 对不可辨识输入输出不确定度。
- 能由独立物理系统推翻，而不是自行给自己打分。

---

## 4. 人物索引：从一个人开始时怎么查

| 人物 | 先看立场 | 再看实证 | 代码入口 | 必须配对阅读 |
|---|---|---|---|---|
| Richard Sutton | [Bitter Lesson](http://www.incompleteideas.net/IncIdeas/BitterLesson.html) | [RL 教材](http://incompleteideas.net/book/the-book-2nd.html) | [Acme](https://github.com/google-deepmind/acme) | 奖励设计与现实经验成本 |
| David Silver | [Era of Experience 演讲](https://www.youtube.com/watch?v=92HsCY8kL50) | [MuZero](https://www.nature.com/articles/s41586-020-03051-4) | [Mctx](https://github.com/google-deepmind/mctx) | Dreamer 与无模型 RL 基线 |
| Yann LeCun | [AMI 架构](https://openreview.net/forum?id=BZ5a1r-kVsf) | [V-JEPA 2](https://arxiv.org/abs/2506.09985) | [vjepa2](https://github.com/facebookresearch/vjepa2) | 表征探针、动作条件预测和 LLM 强基线 |
| Danijar Hafner | [个人论文列表](https://danijar.com/) | [DreamerV3](https://arxiv.org/abs/2301.04104) | [dreamerv3](https://github.com/danijar/dreamerv3) | 接触不连续与长时漂移 |
| David Ha | [World Models 项目页](https://worldmodels.github.io/) | [World Models](https://arxiv.org/abs/1803.10122) | [实验代码](https://github.com/hardmaru/WorldModelsExperiments) | 现代 Dreamer 结果 |
| Demis Hassabis | [官方访谈](https://www.youtube.com/watch?v=PqVbypvxDto) | AlphaGo → MuZero → Gato/Genie | [DeepMind Research](https://github.com/google-deepmind/deepmind-research) | 区分战略叙事和开放实证 |
| Fei-Fei Li | [空间智能 TED](https://www.youtube.com/watch?v=y8NtMZ7VGmU) | ImageNet → NeRF/VGGT 生态 | 暂无 World Labs 完整开放栈 | 几何精度、尺度和持久性测试 |
| Sergey Levine | [Berkeley EECS 主页](https://eecs.berkeley.edu/people/sergey-levine/) | Open X → Octo → π 系列 | [openpi](https://github.com/Physical-Intelligence/openpi) | 非 VLA 控制基线与真实失败率 |
| Chelsea Finn | [Meta-learning 演讲](https://www.youtube.com/watch?v=1QgXQRGj2vE) | [MAML](https://arxiv.org/abs/1703.03400) | [Octo](https://github.com/octo-models/octo) | 新任务适配所需数据量 |
| Jim Fan | [Physical Turing Test](https://www.youtube.com/watch?v=_2NijXqBESI) | MineDojo → Voyager → GR00T | [Voyager](https://github.com/MineDojo/Voyager) | 环境反馈与预训练先验的贡献拆分 |
| Yuke Zhu | [个人主页](https://www.cs.utexas.edu/~yukez/) | 仿真、具身学习、GR00T | [Isaac-GR00T](https://github.com/NVIDIA/Isaac-GR00T) | sim-to-real 与本体适配 |
| Ilya Sutskever | [Dwarkesh 访谈](https://www.youtube.com/watch?v=aR20FWCCjAs) | Transformer/规模化历史论文 | 当前 SSI 无公开训练栈 | 访谈预测不能替代论文 |
| Dario Amodei | [长访谈](https://www.youtube.com/watch?v=n1E9IZfvGMA) | 规模规律、Constitutional AI、可解释性 | [Anthropic Research](https://www.anthropic.com/research) | 闭源结果的可复现边界 |
| Jeff Clune | [AI-GA 演讲](https://www.youtube.com/watch?v=W-ObbKdCOhk) | [POET](https://arxiv.org/abs/1901.01753) | [POET](https://github.com/uber-research/poet) | 自动课程是否产生可迁移能力 |
| François Chollet | [On the Measure of Intelligence](https://arxiv.org/abs/1911.01547) | ARC-AGI/ARC-AGI-2 | [ARC-AGI-2](https://github.com/arcprize/ARC-AGI-2) | 训练污染与任务适应成本 |

## 5. 论坛与信息源优先级

### 第一层：论文及公开评审

- [OpenReview](https://openreview.net/)：ICLR 等会议的正文、版本、评审和作者回复。
- [arXiv](https://arxiv.org/)：看版本历史、作者和引用信息；预印本不等于同行评审。
- [PMLR](https://proceedings.mlr.press/)：ICML、CoRL、AISTATS 等正式论文集。
- [CVF Open Access](https://openaccess.thecvf.com/menu)：CVPR/ICCV/ECCV 论文原文。
- [Nature](https://www.nature.com/) / [Science](https://www.science.org/)：Alpha/MuZero 等正式论文；仍需检查代码开放性。

### 第二层：高价值会议

- 通用学习与模型：[NeurIPS](https://neurips.cc/)、[ICML](https://icml.cc/)、[ICLR](https://iclr.cc/)。
- 机器人与具身：[CoRL](https://www.corl.org/)、[RSS](https://roboticsconference.org/)、[ICRA](https://www.ieee-ras.org/conferences-workshops/fully-sponsored/icra)。
- 空间与视觉：[CVPR](https://cvpr.thecvf.com/)、[3DV](https://3dvconf.github.io/)、[SIGGRAPH](https://www.siggraph.org/)。
- 开放式学习：[GECCO](https://gecco-2026.sigevo.org/)、[ALIFE](https://alife.org/conference/)。

### 第三层：实验室博客和访谈

只用于发现研究问题与理解立场。任何“已经实现”“超越”“通用”的说法，必须回到论文、模型卡、代码和评测集核实。

## 6. 一个人/一个派系的标准调研模板

每次调研只填一张表，避免收藏大量链接却没有判断。

```markdown
# 调研对象：人物 / 派系

## 一句话命题
它认为智能的关键瓶颈是什么？

## 发展轨迹
- 早期代表作：
- 中期转折：
- 当前主张：
- 主张是否发生变化：

## 五个一手来源
1. 纲领文章/访谈：
2. 最强实证论文：
3. 公开评审论坛：
4. 官方代码/权重/数据：
5. 最新失败分析或限制：

## 最强反方
- 人物/派系：
- 反驳点：
- 哪个实验能区分双方：

## 证据审计
- 数据是否公开：
- 代码是否能训练而不只是推理：
- 基线是否公平：
- 是否跨分布：
- 是否报告失败：
- 证据等级：A/B/C/D

## 对 AI2WORLD 的可执行影响
- 应采用：
- 暂不采用：
- 最小验证实验：
- 成功/失败阈值：
```

## 7. AI2WORLD 的建议阅读与复现顺序

### 第 1 阶段：建立共同语言（3-5 天）

1. Sutton 的 [Bitter Lesson](http://www.incompleteideas.net/IncIdeas/BitterLesson.html)。
2. [World Models](https://arxiv.org/abs/1803.10122) 与 [DreamerV3](https://arxiv.org/abs/2301.04104)。
3. LeCun 的 [AMI](https://openreview.net/forum?id=BZ5a1r-kVsf)。
4. [Interaction Networks](https://arxiv.org/abs/1612.00222) 与 [Learning to Simulate](https://arxiv.org/abs/2002.09405)。
5. [Open X-Embodiment](https://arxiv.org/abs/2310.08864) 的数据/动作统一方法。

产出：为每篇材料写“状态、动作、转移、奖励、验证器”五列摘要。

### 第 2 阶段：紧贴当前 M0（1-2 周）

1. 阅读 MuJoCo 接触模型与当前 Mobility Oracle 的假设差异。
2. 把现有五场景转换为对象-接触图。
3. 建立解析 Oracle、简单 MLP、普通 GNN、等变 GNN 四个基线。
4. 严格做旋转、未见几何、法向噪声、间隙变化测试。
5. 用独立 MuJoCo 轨迹区分“瞬时可行”和“实际运动”。

产出：一张模型 × 场景 × 反事实测试矩阵，而不是单一平均准确率。

### 第 3 阶段：动作条件世界模型（2-4 周）

1. 生成短时状态-动作-结果轨迹。
2. 对比显式状态 GNN 与体素/视觉编码器。
3. 分别报告自由运动、接触进入、持续接触、接触退出。
4. 加入 3-10 步 rollout，测穿透、约束违反和漂移。
5. 用模型指导局部材料编辑，再由独立求解器验收。

### 第 4 阶段：再引入大模型/生成模型

只有前三阶段达到阈值后，再评估 V-JEPA 特征、VLA 数据格式、Cosmos 合成数据或 LLM Agent 编排。这样可以明确它们提供的增益，而不是让复杂系统掩盖基本错误。

## 8. 持续跟踪规则

- 每月只新增同时满足两项的项目：有论文/技术报告；有官方代码、权重、数据或完整评测之一。
- 公司博客的新模型先标 `C`，获得论文和代码后再升级。
- 每条记录保存发布日期、最后核验日、仓库 commit/tag 和许可证。
- 对“open source”拆成四列：推理代码、训练代码、权重、训练数据；不能用一个勾概括。
- 所有影响路线选择的论文至少复现一个核心图表或最小实验。
- 与 AI2WORLD 无直接可验证接口的 AGI 预测只进入“观察清单”，不进入开发 backlog。

## 9. 当前最值得持续追踪的 12 个入口

1. [google-deepmind/mujoco](https://github.com/google-deepmind/mujoco)
2. [danijar/dreamerv3](https://github.com/danijar/dreamerv3)
3. [facebookresearch/vjepa2](https://github.com/facebookresearch/vjepa2)
4. [facebookresearch/vggt-omega](https://github.com/facebookresearch/vggt-omega)
5. [google-deepmind/open_x_embodiment](https://github.com/google-deepmind/open_x_embodiment)
6. [octo-models/octo](https://github.com/octo-models/octo)
7. [openvla/openvla](https://github.com/openvla/openvla)
8. [Physical-Intelligence/openpi](https://github.com/Physical-Intelligence/openpi)
9. [NVIDIA/Isaac-GR00T](https://github.com/NVIDIA/Isaac-GR00T)
10. [NVIDIA/cosmos](https://github.com/NVIDIA/cosmos)
11. [google-deepmind/deepmind-research/learning_to_simulate](https://github.com/google-deepmind/deepmind-research/tree/master/learning_to_simulate)
12. [arcprize/ARC-AGI-2](https://github.com/arcprize/ARC-AGI-2)

这份清单的核心不是预测哪一派最终“获胜”，而是持续寻找能被 AI2WORLD 小实验区分的技术命题。对本项目而言，最有价值的前沿不是最宏大的叙事，而是能让机械状态、接触、动作后果和结构编辑变得更准确、更可迁移、更容易被独立验证的方法。
