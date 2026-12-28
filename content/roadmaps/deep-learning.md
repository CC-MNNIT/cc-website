+++
title = "Deep Learning Roadmap"
weight = 4
description = "A path from a single neuron to production deep learning: three shared phases (fundamentals, training, PyTorch), then three deep-dive tracks in NLP, Reinforcement Learning, and Computer Vision."

[extra]
difficulty = "Intermediate to Advanced"
estimated_time = "8–10 Months (12–15 hrs/week with one main track)"
prerequisites = "Phases 1–3 of the Machine Learning Roadmap (Python/NumPy, Linear Algebra & Calculus, ML basics)"
badge = "NEW"
toc_expand = true

# Landing page carousel
carousel_image = "roadmaps/deep-learning-cyber.webp"
carousel_title = "Deep Learning"
carousel_description = "Go from a single neuron and PyTorch fundamentals to NLP & LLMs, Reinforcement Learning, and Computer Vision."
+++

A path from a single neuron to production deep learning: **three shared phases**, then **three tracks** in **Natural Language Processing (NLP)**, **Reinforcement Learning (RL)**, and **Image Processing & Computer Vision**. Do **Phases 1–3 in order**. After that, pick **one track** to go deep in and skim the others.

{% <mermaid> %}
flowchart LR
    P1["Phase 1<br/>NN Fundamentals<br/>(3–4 wks)"] --> P2["Phase 2<br/>Optimizers &amp; Training<br/>(3–4 wks)"]
    P2 --> P3["Phase 3<br/>PyTorch &amp; Deploy<br/>(2–3 wks)"]
    P3 --> TA["Track A<br/>NLP &amp; LLMs<br/>(12–14 wks)"]
    P3 --> TB["Track B<br/>Reinforcement Learning<br/>(12–14 wks)"]
    P3 --> TC["Track C<br/>Computer Vision<br/>(12–14 wks)"]
{% </mermaid> %}

---

## Before You Start

You should be comfortable with the first three phases of the **[Machine Learning Roadmap](@/roadmaps/machine-learning.md)**. In particular:

* **Python**: NumPy, Pandas, Matplotlib, and basic classes (PyTorch models are classes)
* **Math**: matrix multiplication, derivatives, the chain rule, gradients, basic probability
* **ML basics**: train/validation/test splits, overfitting, logistic regression, gradient descent

{% <alert_info> %}
**Shaky on the math?** Watch **3Blue1Brown's *Essence of Linear Algebra*** again before going further — it pays back every hour you spend on it.
{% </alert_info> %}

---

## Phase 1: Neural Network Fundamentals (3–4 weeks)

A neural network is a chain of simple functions whose weights are tuned to reduce a loss. Learn the loop: **forward pass → loss → backward pass → weight update**.

{% <mermaid> %}
flowchart LR
    X["Input Batch x"] --> F["Forward Pass<br/>z = Wx + b, a = f(z)"]
    F --> L["Loss L(y_hat, y)"]
    L --> B["Backward Pass<br/>Chain Rule dL/dW"]
    B --> U["Weight Update<br/>W = W - lr * dL/dW"]
    U --> F
{% </mermaid> %}

### 1.1 Building Blocks

* **Perceptron**: weighted sum plus threshold; why one perceptron cannot solve XOR
* **Multi-layer perceptron (MLP)**: layers, hidden units, weights and biases, universal approximation
* **Activation functions**: Sigmoid, Tanh, ReLU, Leaky ReLU, GELU, Softmax; dead ReLUs and saturation
* **Loss functions**: MSE and MAE for regression, binary and categorical cross-entropy for classification

### 1.2 Propagation

* **Forward propagation**: matrix form layer by layer; track the shape of every tensor
* **Computational graphs**: every operation is a node with a local derivative
* **Backpropagation**: chain rule applied from the loss back to each weight
* **Gradient problems**: vanishing and exploding gradients, and why depth causes them
* **Gradient descent**: batch, stochastic and mini-batch; epochs, batch size, learning rate

### 1.3 Build These Yourself

* [ ] A perceptron for AND and OR in NumPy
* [ ] A tiny autograd engine ([Karpathy's `micrograd`](https://github.com/karpathy/micrograd))
* [ ] A 2-layer MLP on MNIST in NumPy only, with backprop written by hand
* [ ] A gradient check comparing your analytical gradients with numerical ones

### 1.4 Phase 1 Resources

{{<pretty_link url="https://www.youtube.com/playlist?list=PLZHQObOWTQDNU6R1_67000Dx_ZCJB-3pi" title="3Blue1Brown — Neural Networks" description="Intuition first: the clearest visual explanation of neural networks, gradient descent, and backpropagation anywhere on the internet." />}}

{{<pretty_link url="https://www.youtube.com/@statquest" title="StatQuest with Josh Starmer — Neural Networks Playlist" description="Step-by-step math broken down into gentle, crystal-clear lessons without skipping the mechanics." />}}

{{<pretty_link url="https://karpathy.ai/zero-to-hero.html" title="Andrej Karpathy — Neural Networks: Zero to Hero" description="Code from scratch: build micrograd, a language model, and GPT line-by-line alongside one of the field's best educators." />}}

{{<pretty_link url="https://www.youtube.com/playlist?list=PLPTV0NXA_ZSgsLAr8FUfKJNjNZUDMhQb2" title="CampusX — 100 Days of Deep Learning (Hindi)" description="Comprehensive Hindi-language playlist covering neural network math, backpropagation, optimizers, and architectures." />}}

{{<pretty_link url="http://neuralnetworksanddeeplearning.com/" title="Neural Networks and Deep Learning — Michael Nielsen" description="Free online book building intuition and mathematical fluency from a single neuron up to deep architectures." />}}

{% <alert_info> %}
**Advice**: Derive backprop on paper once for a 2-layer network. It feels slow, and it makes every later architecture easier.
{% </alert_info> %}

---

## Phase 2: Optimizers and Training Deep Networks (3–4 weeks)

Most deep learning failures are **training failures**, so this phase matters as much as the architectures.

### 2.1 Optimizers, in the Order They Were Built

| Optimizer | Core Idea | Use It When |
| :--- | :--- | :--- |
| **SGD** | Step against the mini-batch gradient | Baseline; simple problems |
| **SGD + Momentum** | Keep a running velocity to damp zig-zags | CNNs, with a learning rate schedule |
| **Nesterov** | Look ahead before computing the gradient | A small upgrade on momentum |
| **AdaGrad** | Per-parameter rate from all past squared gradients | Sparse features |
| **RMSProp** | AdaGrad with a decaying average | RNNs and RL |
| **Adam** | Momentum + RMSProp + bias correction | Good first choice |
| **AdamW** | Adam with weight decay applied separately | Transformers |

### 2.2 Making Training Work

* **Initialization**: why all-zeros fails; Xavier/Glorot and He initialization
* **Normalization**: Batch Norm, Layer Norm, Group Norm, RMSNorm
* **Regularization**: L1/L2, weight decay, dropout, early stopping, data augmentation, label smoothing
* **Learning rate**: schedules (step, cosine), warmup, learning rate finder
* **Stability and speed**: gradient clipping, gradient accumulation, mixed precision
* **Depth**: residual (skip) connections
* **Tuning**: random search, [Optuna](https://www.optuna.org/), experiment tracking with [Weights & Biases](https://wandb.ai/site)

### 2.3 Debugging Checklist

* [ ] Check the initial loss is sensible (about `ln(C)` for `C` balanced classes).
* [ ] **Overfit one small batch.** If you can't, there is a bug in your model or training loop.
* [ ] Plot training and validation curves together.
* [ ] Change one thing at a time and log it.

### 2.4 Phase 2 Resources

{{<pretty_link url="https://www.youtube.com/playlist?list=PLPTV0NXA_ZSgsLAr8FUfKJNjNZUDMhQb2" title="CampusX — 100 Days of Deep Learning (Optimizers & Regularization)" description="Clear walkthroughs of every optimizer from SGD to AdamW, normalization layers, and regularization." />}}

{{<pretty_link url="https://www.youtube.com/@krishnaik06" title="Krish Naik — Deep Learning & NLP Playlists" description="Practical, implementation-focused tutorials covering training loops, regularization, and deployment." />}}

{{<pretty_link url="https://karpathy.github.io/2019/04/25/recipe/" title="Andrej Karpathy — A Recipe for Training Neural Networks" description="The canonical debugging and training-discipline blog post every deep learning engineer rereads." />}}

---

## Phase 3: PyTorch (2–3 weeks)

Pick **PyTorch** first; learn TensorFlow/Keras later only if a project needs it.

* Tensors, broadcasting, GPU usage
* Autograd: `requires_grad`, `backward()`, zeroing gradients (`optimizer.zero_grad()`)
* `nn.Module`, `Dataset`, `DataLoader`
* Writing your own training and validation loop
* Saving and loading checkpoints, transfer learning
* **Deployment basics**: ONNX export, FastAPI, Gradio or Streamlit demos, Docker

**Project**: Train an image classifier on **CIFAR-10**, track experiments, and ship it as a small web demo.

### Phase 3 Resources

{{<pretty_link url="https://pytorch.org/tutorials/" title="Official PyTorch Tutorials" description="Authoritative guides covering tensors, autograd, nn.Module, transfer learning, and ONNX export." />}}

{{<pretty_link url="https://www.learnpytorch.io/" title="Learn PyTorch (Daniel Bourke)" description="Free, hands-on, code-first book taking you from PyTorch fundamentals to custom datasets and model deployment." />}}

{{<pretty_link url="https://course.fast.ai/" title="fast.ai — Practical Deep Learning for Coders" description="Top-down, code-first deep learning course that gets you training state-of-the-art models quickly." />}}

{{<pretty_link url="https://d2l.ai/" title="Dive into Deep Learning (d2l.ai)" description="Interactive open-source textbook with math, figures, and runnable PyTorch implementations across every major architecture." />}}

---

## Track A: Natural Language Processing (12–14 weeks)

Each model here fixes a weakness of the one before it, so learn them in order.

{% <mermaid> %}
flowchart LR
    A1["A1: TF-IDF &amp;<br/>Embeddings"] --> A2["A2: RNNs<br/>(Hidden State)"]
    A2 --> A3["A3: LSTM / GRU<br/>(Gated Memory)"]
    A3 --> A4["A4: Seq2Seq &amp;<br/>Attention"]
    A4 --> A5["A5: Transformers<br/>(Self-Attention)"]
    A5 --> A6["A6: LLMs<br/>(LoRA, RLHF, RAG)"]
{% </mermaid> %}

### A1. Text Basics and Embeddings (2 weeks)

* Cleaning, tokenization, stemming, lemmatization, stop words
* Bag of Words, n-grams, TF-IDF
* Word2Vec (CBOW, Skip-gram), GloVe, FastText
* Subword tokenization: Byte Pair Encoding (BPE), WordPiece
* **Project**: Spam or sentiment classifier with TF-IDF, then with embeddings. Compare them.

### A2. RNN (2 weeks)

* One hidden state carried across time steps, same weights at every step
* Shapes: one-to-many, many-to-one, many-to-many
* Backpropagation Through Time (BPTT) and truncated BPTT
* Why gradients vanish or explode over long sequences; gradient clipping
* Bidirectional and stacked RNNs
* **Project**: Character-level name or text generator written from scratch.

### A3. LSTM and GRU (2 weeks)

| Property | RNN | LSTM | GRU |
| :--- | :--- | :--- | :--- |
| **Memory** | Hidden state | Cell state + hidden state | Hidden state |
| **Gates** | None | Forget, input, output | Update, reset |
| **Long-range memory** | Weak | Strong | Strong |
| **Cost** | Lowest | Highest | Middle |

* Write out each LSTM gate equation and say what it keeps or discards
* Understand why the additive cell state helps gradients flow
* **Project**: Next-word prediction or time-series forecasting; compare all three (RNN, LSTM, GRU).

### A4. Seq2Seq and Attention (1–2 weeks)

* Encoder–decoder and the fixed-vector bottleneck
* Bahdanau (additive) and Luong (multiplicative) attention
* Teacher forcing, greedy decoding, beam search, BLEU score
* **Project**: Small English–Hindi translator, with attention maps plotted.

### A5. Transformers (3 weeks)

* Self-attention with Query, Key, and Value
* Scaled dot-product attention and why we divide by {% <math> %}\sqrt{d_k}{% </math> %}
* Multi-head attention
* Positional encodings: sinusoidal, learned, rotary (RoPE)
* Residuals, Layer Norm, feed-forward block
* Causal masking and cross-attention
* Encoder-only (BERT), decoder-only (GPT), encoder–decoder (T5)
* **Project**: Build a small GPT from scratch, following Karpathy.

### A6. LLMs (2–3 weeks)

* Pretraining, fine-tuning, LoRA and QLoRA
* Instruction tuning, RLHF, DPO
* Sampling: temperature, top-k, top-p
* Embedding search and Retrieval-Augmented Generation (RAG)
* Evaluation and hallucination
* **Project**: A RAG assistant over your college notes, or fine-tune a small model with LoRA.

### Track A Resources

{{<pretty_link url="https://karpathy.github.io/2015/05/21/rnn-effectiveness/" title="The Unreasonable Effectiveness of Recurrent Neural Networks — Karpathy" description="The classic intuition-building essay on RNNs and character-level language modeling." />}}

{{<pretty_link url="https://colah.github.io/posts/2015-08-Understanding-LSTMs/" title="Understanding LSTM Networks — Chris Olah" description="The clearest visual walkthrough of RNNs, LSTMs, and gated cell states ever written." />}}

{{<pretty_link url="https://jalammar.github.io/illustrated-transformer/" title="The Illustrated Transformer — Jay Alammar" description="Visual, step-by-step guide to self-attention, multi-head attention, and the full Transformer block." />}}

{{<pretty_link url="https://arxiv.org/abs/1706.03762" title="Attention Is All You Need (Vaswani et al.)" description="The original Transformer paper — read this once you understand the mechanics from The Illustrated Transformer." />}}

{{<pretty_link url="https://web.stanford.edu/class/cs224n/" title="Stanford CS224N — Natural Language Processing with Deep Learning" description="University-level lectures and assignments covering word vectors, RNNs, Transformers, and LLMs." />}}

{{<pretty_link url="https://huggingface.co/learn/nlp-course" title="Hugging Face NLP Course" description="Free, hands-on course covering Transformers, tokenizers, fine-tuning, and modern open-source NLP tooling." />}}

---

## Track B: Reinforcement Learning (12–14 weeks)

An agent learns by acting and receiving rewards. Learn the **tabular methods well** before adding neural networks.

### B1. Foundations (2 weeks)

* Agent, environment, state, action, reward, policy, return, discount factor
* Multi-armed bandits: ε-greedy, UCB, exploration vs. exploitation
* Markov Decision Processes (MDPs)
* Value functions `V` and `Q`, Bellman equations

### B2. Tabular Methods (3 weeks)

* Dynamic programming: policy iteration, value iteration
* Monte Carlo methods
* Temporal Difference learning, SARSA, Q-learning
* On-policy vs. off-policy, n-step returns
* **Project**: Solve `FrozenLake` and `Taxi` in Gymnasium with Q-learning.

### B3. Value-Based Deep RL (2–3 weeks)

* Deep Q-Network (DQN): replay buffer, target network
* Double DQN, Dueling DQN, Prioritized Replay
* **Project**: `CartPole`, then `LunarLander`, then an Atari game.

### B4. Policy Gradients and Actor–Critic (3 weeks)

* Policy gradient theorem, REINFORCE, baselines
* A2C and A3C, Generalized Advantage Estimation (GAE)
* TRPO and PPO
* Continuous control: DDPG, TD3, SAC
* **Project**: Implement PPO yourself, then compare with Stable-Baselines3.

### B5. Advanced Topics (2–3 weeks)

* Model-based RL, Monte Carlo Tree Search (MCTS), AlphaZero
* Imitation and offline RL, reward shaping
* Multi-agent RL
* Sim-to-real for robotics
* RLHF, which connects back to Track A

### Track B Resources

{{<pretty_link url="https://www.davidsilver.uk/teaching/" title="David Silver — Reinforcement Learning Course" description="Start here: the classic foundational RL lecture series from DeepMind." />}}

{{<pretty_link url="http://incompleteideas.net/book/the-book-2nd.html" title="Sutton & Barto — Reinforcement Learning: An Introduction" description="The definitive free textbook for RL theory, MDPs, tabular methods, and policy gradients." />}}

{{<pretty_link url="https://huggingface.co/learn/deep-rl-course" title="Hugging Face Deep RL Course" description="Hands-on course training agents from Q-learning to PPO with interactive leaderboards." />}}

{{<pretty_link url="https://spinningup.openai.com/" title="OpenAI Spinning Up in Deep RL" description="Theory-to-code guide with clean, readable PyTorch implementations of VPG, TRPO, PPO, DDPG, TD3, and SAC." />}}

{{<pretty_link url="https://web.stanford.edu/class/cs234/" title="Stanford CS234 — Reinforcement Learning" description="University-level RL lectures covering tabular methods, deep Q-learning, and policy optimization." />}}

{{<pretty_link url="https://rail.eecs.berkeley.edu/deeprlcourse/" title="Berkeley CS285 — Deep Reinforcement Learning" description="Graduate-level deep RL course covering advanced actor-critic, model-based RL, and offline RL." />}}

{% <alert_warning> %}
**Advice**: RL code fails silently. Test on `CartPole` first, run several random seeds, and plot the reward curves.
{% </alert_warning> %}

---

## Track C: Image Processing and Computer Vision (12–14 weeks)

Start with **what an image is**, then learn how networks see it.

### C1. Classical Image Processing (2 weeks)

* Pixels, channels, color spaces (RGB, HSV, grayscale)
* Filtering and convolution: blur, sharpen, median
* Edges: Sobel, Canny
* Thresholding, morphology, contours, histograms
* Geometric transforms; features such as Harris, SIFT, ORB
* **Project**: A document scanner in OpenCV.

### C2. CNN Fundamentals (2 weeks)

* Convolution, kernels, stride, padding, pooling
* Output size: {% <math> %}\lfloor \frac{W - K + 2P}{S} \rfloor + 1{% </math> %}
* Receptive field, parameter sharing
* Data augmentation and visualizing feature maps (Grad-CAM)

### C3. CNN Architectures and Transfer Learning (2 weeks)

* `LeNet → AlexNet → VGG → Inception → ResNet → MobileNet → EfficientNet → ConvNeXt`
* Fine-tuning and feature extraction
* **Project**: Plant disease or medical image classifier with a pretrained ResNet.

### C4. Detection and Segmentation (3 weeks)

* IoU, non-maximum suppression (NMS), mAP
* Two-stage detectors: R-CNN family
* One-stage detectors: YOLO, SSD; transformer-based DETR
* Segmentation: FCN, U-Net, Mask R-CNN, Segment Anything (SAM)
* **Project**: A custom YOLO detector on a dataset you label yourself.

### C5. Modern Vision (3–4 weeks)

* Vision Transformers (ViT), Swin
* Self-supervised learning (contrastive methods, DINO), CLIP
* Generative models: autoencoders, VAEs, GANs, diffusion
* Video, optical flow, depth estimation, 3D vision (NeRF, Gaussian Splatting)

### Track C Resources

{{<pretty_link url="https://web.stanford.edu/class/cs231n/" title="Stanford CS231n — Deep Learning for Computer Vision" description="Course of choice: lectures, notes, and assignments covering CNNs, detection, segmentation, ViTs, and generative vision." />}}

{{<pretty_link url="https://docs.opencv.org/" title="Official OpenCV Tutorials" description="Authoritative reference for classical image processing, filtering, edge detection, and feature matching." />}}

{{<pretty_link url="https://docs.ultralytics.com/" title="Ultralytics YOLO Documentation" description="Practical guides for training, evaluating, and deploying custom YOLO object-detection and segmentation models." />}}

{{<pretty_link url="https://huggingface.co/learn/diffusion-course" title="Hugging Face Diffusion Models Course" description="Free hands-on course covering denoising diffusion models, Stable Diffusion, and modern generative vision." />}}

---

## Recommended Timeline

About **8–10 months** with one main track, at **12–15 hours a week**. Adjust to your pace.

| Months | Focus | Milestone |
| :--- | :--- | :--- |
| **1** | Phase 1 | Backprop from scratch in NumPy |
| **2** | Phases 2 and 3 | Tracked and deployed CIFAR-10 model |
| **3–5** | Main track | Two or three projects |
| **6** | Basics of the other two tracks | One small project in each |
| **7–10** | Specialization | One strong project, paper reimplementation or competition |

---

## Practical Advice

* **One resource per topic.** Finish a playlist before starting another.
* **Watch, close, rebuild.** Rewrite the code from memory after each video.
* **Read papers from month 3.** Start with AlexNet, ResNet, *Attention Is All You Need*, DQN, and PPO.
* **Compute**: use free GPUs on [Kaggle](https://www.kaggle.com/) and Google Colab.
* **Build in public**: keep a clean GitHub with a README, results, and a demo per project.
* **AI tools**: use AI tools to understand concepts and documentation, but don't copy code directly.

---

## Community and Support

* Participate in ML events and workshops organized by **CC Club**.
* Join relevant Discord servers.
* Be active on [Kaggle](https://www.kaggle.com/): competitions, notebooks, and discussions.

---

## Where to Next in the CC Ecosystem

* **[Machine Learning Roadmap](@/roadmaps/machine-learning.md)** — the prerequisite foundation covering Python/NumPy, Linear Algebra, Calculus, and classical ML.
* **[DevOps Roadmap](@/roadmaps/devops.md)** — take your trained PyTorch/ONNX models into Docker, Kubernetes, and production GPU serving.
* **[Open Source Contribution Roadmap](@/roadmaps/open-source.md)** — contribute to PyTorch, Hugging Face, scikit-learn, or OpenCV (and turn it into a **[GSoC 2027](@/roadmaps/gsoc.md)** project).
