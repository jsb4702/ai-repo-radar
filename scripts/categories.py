"""
카테고리 정의 — 규칙기반 분류용 (1단).
각 카테고리 = GitHub topics(우선) + description 키워드(보조).
순서 = 우선순위(구체적 → 광범위). 위에서부터 먼저 매칭되면 확정.
못 거른 repo만 로컬 LLM(2단)으로 분류.
키워드는 부분 문자열 비교다. 짧아서 엉뚱한 단어에 걸리는 말(cad → academic·caddy)은
_w("cad") 처럼 단어 경계 정규식으로 넣는다.
"""
import re


def _w(word):
    """단어 단위로만 맞는 키워드 (academic 의 cad, brevity 의 revit 같은 오탐 방지)."""
    return re.compile(rf"(?<![a-z0-9]){re.escape(word)}(?![a-z0-9])")


# (카테고리, topics 집합, 키워드 집합) — 위일수록 우선
CATEGORIES = [
    # AI/에이전트 보안 — 악성 스킬·플러그인·MCP 공급망 공격, 프롬프트 인젝션,
    # 모델 탈취/포이즈닝, LLM 레드팀·취약점 스캔, 가드레일. 최상위 우선순위:
    # 보안 전용 repo는 generic(MCP·Agent·Eval)보다 먼저 잡아 한곳에 모은다.
    ("Security", {
        "ai-security", "llm-security", "ml-security", "model-security", "ai-safety",
        "prompt-injection", "jailbreak", "llm-jailbreak", "llm-guardrails", "guardrails",
        "red-teaming", "ai-red-teaming", "llm-red-teaming", "red-team",
        "adversarial-attacks", "adversarial-machine-learning", "adversarial-examples",
        "adversarial-ml", "supply-chain-security", "mcp-security", "agent-security",
        "llm-vulnerability", "vulnerability-scanner", "ai-red-team", "model-poisoning",
    }, {
        "ai security", "llm security", "prompt injection", "jailbreak", "red teaming",
        "red-teaming", "adversarial attack", "supply chain", "vulnerability scanner",
        "agent security", "model security", "guardrail", "ai safety", "data exfiltration",
        "model poisoning", "secure your llm", "secure your ai", "malicious model",
    }),
    # CAD·3D 모델링(2026-12-12 추가) — MCP·Agent 보다 앞에 둔다. SolidWorks·Blender 용
    # MCP 서버나 에이전트 스킬도 도구 종류가 아니라 CAD·3D 쪽에 모아 보려는 것.
    ("CAD", {
        "cad", "3d-cad", "2d-cad", "cad-cam", "cad-software", "cad-kernel", "cad-viewer",
        "cad-automation", "cad-generation", "text-to-cad", "code-cad", "computer-aided-design",
        "parametric-cad", "parametric-modeling", "parametric-design", "technical-drawing",
        "technical-drawings", "brep", "b-rep", "nurbs", "step-file", "opencascade", "occt",
        "openscad", "freecad", "freecad-addon", "freecad-workbench", "freecad-macros",
        "cadquery", "build123d", "solidworks", "solidworks-api", "fusion360", "fusion-360",
        "autodesk-fusion", "onshape", "catia", "siemens-nx", "autocad", "autolisp", "librecad",
        "dxf", "dwg", "ifc", "bim", "openbim", "ifcopenshell", "revit", "revit-api", "archicad",
        "grasshopper", "grasshopper3d", "rhino3d", "rhinocommon", "sketchup",
    }, {
        _w("cad"), "computer-aided design", "computer aided design", "solidworks", "freecad",
        "openscad", "autocad", "cadquery", "build123d", "opencascade", "open cascade",
        "fusion 360", "sketchup", "parametric model", "boundary representation",
        "building information model", _w("bim"), _w("ifc"), _w("dwg"), _w("dxf"), _w("revit"),
        _w("step files"), _w("nurbs"),
    }),
    ("3D-Modeling", {
        "3d-modeling", "3d-modelling", "3d-models", "3d-model", "3d-scanning",
        "3d-generation", "text-to-3d", "image-to-3d",
        "3d-reconstruction", "gaussian-splatting", "3d-gaussian-splatting", "3dgs",
        "neural-radiance-fields", "photogrammetry", "multi-view-stereo",
        "surface-reconstruction", "mesh-processing", "mesh-generation", "geometry-processing",
        "retopology", "blender", "blender3d", "blender-addon", "blender-addons",
        "blender-python", "blender-mcp", "orcaslicer", "3mf",
    }, {
        "3d model", "3d-model", "3d print", "3d-print", "3d reconstruction", "3d generation",
        "3d asset", "3d mesh", "3d scan", "text-to-3d", "image-to-3d", "gaussian splat",
        "radiance field", "photogrammetry", "structure from motion", "mesh generation",
        "mesh processing", _w("blender"),
    }),
    ("MCP", {
        "mcp", "mcp-server", "mcp-servers", "model-context-protocol", "mcp-client",
    }, {
        "mcp server", "model context protocol", "mcp servers",
    }),
    ("Browser", {
        "web-scraping", "browser-automation", "scraping", "crawler", "web-agent",
        "browser-use", "web-automation", "scraper",
    }, {
        "web scraping", "browser automation", "crawl the web", "scrape the web",
        "browser agent",
    }),
    ("Agent", {
        "ai-agent", "ai-agents", "llm-agent", "autonomous-agents", "agents",
        "multi-agent", "agentic", "autonomous-ai", "agent-framework", "ai-agent-framework",
    }, {
        "ai agent", "autonomous agent", "multi-agent", "agentic", "tool use",
        "function calling", "agent framework",
    }),
    ("RAG", {
        "rag", "retrieval-augmented-generation", "vector-database", "vector-search",
        "embeddings", "semantic-search", "vector-store", "vectordb", "knowledge-base",
    }, {
        "retrieval-augmented", "rag pipeline", "vector store", "vector database",
        "semantic search", "embedding", "knowledge base",
    }),
    ("Fine-tuning", {
        "fine-tuning", "finetuning", "lora", "qlora", "rlhf", "peft",
        "instruction-tuning", "model-training", "sft", "dpo", "training",
    }, {
        "fine-tune", "fine-tuning", "instruction tuning", "lora", "rlhf",
        "supervised fine", "train your own", "pretraining",
    }),
    ("Multimodal", {
        "multimodal", "vision-language-model", "vlm", "multimodal-llm",
        "image-text", "multi-modal", "vision-language",
    }, {
        "multimodal", "vision-language", "vision language", "image and text",
    }),
    ("Code-AI", {
        "code-generation", "copilot", "code-assistant", "ai-coding",
        "code-completion", "coding-assistant", "code-llm", "ai-pair-programming",
        "developer-tools",
    }, {
        "code generation", "coding assistant", "ai pair", "copilot",
        "code completion", "autocomplete code", "coding agent",
    }),
    ("Robotics", {
        "robotics", "embodied-ai", "robot-learning", "manipulation", "ros",
        "robot", "embodied", "autonomous-driving", "self-driving",
    }, {
        "embodied", "robot learning", "manipulation", "autonomous driving",
        "self-driving",
    }),
    ("RL", {
        "reinforcement-learning", "deep-reinforcement-learning", "rl",
        "q-learning", "policy-gradient", "rlhf-training", "multi-agent-rl",
    }, {
        "reinforcement learning", "policy gradient", "q-learning",
        "reward model", "markov decision",
    }),
    ("Vision", {
        "computer-vision", "image-generation", "diffusion-models", "stable-diffusion",
        "object-detection", "segmentation", "image-classification", "ocr",
        "text-to-image", "image-editing", "face-recognition", "pose-estimation",
        "video-generation", "image-to-image", "super-resolution",
    }, {
        "computer vision", "image generation", "object detection", "segmentation",
        "diffusion", "text-to-image", "image editing", "video generation",
    }),
    ("Audio-Speech", {
        "speech-recognition", "text-to-speech", "tts", "asr", "speech-to-text",
        "voice-cloning", "audio-generation", "whisper", "music-generation",
        "speech-synthesis", "voice", "audio", "speech",
    }, {
        "speech recognition", "text to speech", "speech to text", "voice clon",
        "audio generation", "music generation", "speech synthesis",
    }),
    ("NLP", {
        "nlp", "natural-language-processing", "text-classification",
        "named-entity-recognition", "sentiment-analysis", "machine-translation",
        "question-answering", "summarization", "ner", "topic-modeling",
    }, {
        "natural language processing", "text classification", "named entity",
        "sentiment analysis", "machine translation", "summarization",
    }),
    ("Eval", {
        "evaluation", "benchmark", "llm-evaluation", "model-evaluation", "eval",
        "benchmarking", "leaderboard", "llm-eval", "guardrails", "observability",
    }, {
        "evaluation framework", "llm evaluation", "benchmark", "leaderboard",
        "guardrail", "red teaming", "model evaluation",
    }),
    ("MLOps", {
        "mlops", "model-serving", "ml-infrastructure", "experiment-tracking",
        "model-deployment", "inference", "ml-pipeline", "feature-store",
        "model-monitoring", "llmops", "llm-serving", "quantization",
        "inference-engine", "gpu", "distributed-training",
        # 하네스 패리티: LLM 게이트웨이·라우터·옵저버빌리티·KV캐시 (harness-radar router·cost 신호)
        "llm-gateway", "ai-gateway", "llm-router", "semantic-router",
        "llm-observability", "kv-cache", "prompt-caching",
    }, {
        "model serving", "model deployment", "inference server", "ml pipeline",
        "experiment tracking", "feature store", "quantization", "llm serving",
        "llm gateway", "ai gateway", "llm router", "semantic router",
        "llm observability", "kv cache",
    }),
    ("Dataset", {
        "dataset", "datasets", "data-annotation", "synthetic-data",
        "data-labeling", "data-curation",
    }, {
        "dataset", "data annotation", "synthetic data", "data labeling",
        "data curation",
    }),
    ("Prompt", {
        "prompt-engineering", "prompts", "system-prompt", "jailbreak",
        "awesome-prompts", "prompt", "prompt-injection",
    }, {
        "prompt engineering", "system prompt", "collection of prompts",
        "prompt library", "prompt template",
    }),
    ("LLM", {
        "llm", "large-language-models", "large-language-model", "gpt",
        "transformers", "language-model", "prompt-engineering", "chatbot",
        "openai", "foundation-models", "llama", "mistral", "gemini", "claude",
        "deepseek", "qwen", "rag-chatbot", "chatgpt",
    }, {
        "large language model", "language model", "prompt engineering", "chatbot",
        "foundation model", "gpt", "instruction-following",
    }),
    # 3D-Modeling 의 느슨한 신호 — 로봇(LiDAR, 3D 프린트 부품을 쓰는 로봇팔)·비전·게임 쪽과
    # 겹치는 말이라 위 카테고리가 먼저 가져가고 남은 것만 잡는다. 이름이 같으므로 화면에서는 위 3D-Modeling 과 한 탭이다.
    ("3D-Modeling", {
        "3d", "point-cloud", "point-clouds", "pointcloud", "nerf", "gltf", "glb",
        "3d-graphics", "3d-vision", "computational-geometry", "openusd",
        "3d-printing", "3d-printer", "3d-print", "3d-viewer", "structure-from-motion",
    }, {
        "point cloud", "pointcloud", _w("gltf"),
    }),
    # ↓ 낮은 우선순위: 위 구체 카테고리 다 놓친 leftover만 잡음 (범용 ML·교육)
    ("Learning", {
        "tutorial", "tutorials", "course", "awesome", "awesome-list", "roadmap",
        "lessons", "learning-resources", "education", "examples", "book",
        "curriculum", "study",
    }, {
        "tutorial", "course", "lessons", "roadmap", "for beginners",
        "from scratch", "awesome list", "learning path", "study",
    }),
    ("Framework", {
        "machine-learning", "deep-learning", "pytorch", "tensorflow",
        "scikit-learn", "jax", "keras", "neural-network", "neural-networks",
        "onnx", "ml", "deep-neural-networks", "numpy", "data-science",
    }, {
        "machine learning framework", "deep learning framework",
        "neural network library", "machine learning library", "ml framework",
    }),
]

FALLBACK = "Other"  # 규칙으로 못 거른 거 → 나중에 LLM 분류 대상


def classify(topics, description, language=None):
    """topics/description으로 카테고리 1개 반환. 못 정하면 FALLBACK."""
    topics_set = {t.lower() for t in (topics or [])}
    desc = (description or "").lower()

    # 1순위: topics 정확 매칭 (구체적 카테고리 먼저)
    for cat, cat_topics, _ in CATEGORIES:
        if topics_set & cat_topics:
            return cat
    # 2순위: description 키워드
    for cat, _, keywords in CATEGORIES:
        if any(kw in desc if isinstance(kw, str) else kw.search(desc) for kw in keywords):
            return cat
    return FALLBACK


# ---- 이름·설명 검색 결과를 받을 카테고리 --------------------------------
# CAD·3D 는 토픽을 안 다는 repo 가 많아(2026-12-12 실측: FreeCAD 34개 중 10개) SEED_PHRASES 로
# 이름·설명도 검색한다. 검색이 느슨하므로 여기 적힌 카테고리로 분류된 것만 받는다.
DESIGN_CATEGORIES = {"CAD", "3D-Modeling"}


# ---- 가짜 설치·복제 의심 repo 제외 (전 카테고리) --------------------------
# crack-propagation·crack-detection 같은 정상 토픽은 안 걸린다.
_CRACK_TOPIC = re.compile(r"(^|-)(crack(ed)?|keygen)($|-(19|20)\d\d$)")
_INSTALL_TOPIC = re.compile(
    r"^(how-to-(install|setup|download|get)-|guide-setup-|download-)|(^|-)full-installer($|-)")
# 이름+출생연도 꼴 계정 — 같은 날 여러 개 만들어져 소스 없는 애드온 zip 만 올리는 유형
_THROWAWAY_OWNER = re.compile(r"^[a-z]{6,}19[5-9]\d$")


def looks_fake(repo, age_days):
    """가짜 설치 페이지·크랙·복제 유포로 의심되는 repo 면 True. repo 는 GitHub Search 응답 원본.

    2026-12-12 실측(7,000여 개 중 250여 개 확인)에서 의심 repo 는 별이 50~450개인데도
    fork 3개 이하, 열린 이슈 0개였다. 같은 시기 정상 repo 는 이슈가 있거나 fork 가 4개
    이상이라, 이 "반응 없음"을 기준으로 삼고 소스 유무·나이·토픽과 겹칠 때만 뺀다.
    """
    stars, forks = repo.get("stargazers_count", 0), repo.get("forks_count", 0)
    no_reaction = forks <= 3 and forks < 0.04 * stars and not repo.get("open_issues_count", 0)
    no_source = repo.get("language") in (None, "HTML")
    topics = repo.get("topics") or []

    if any(_CRACK_TOPIC.search(t) for t in topics) and (no_source or no_reaction):
        return True
    if any(_INSTALL_TOPIC.search(t) for t in topics) and no_reaction:
        return True
    if no_source and age_days <= 180:
        owner = (repo.get("full_name") or "").split("/")[0].lower()
        return no_reaction or bool(_THROWAWAY_OWNER.match(owner))
    return False


def find_clones(repos):
    """같은 설명을 여러 계정이 베껴 올린 복제 repo 이름 집합. repos = [(원본 응답, age_days), ...]

    2026-12-12 실측: 설명 앞 60자가 같은 계정이 3개 이상이면 전부 복제 무리였고(최대 계정
    65개·repo 115개), 정상 repo 끼리는 2개까지였다. fork 수를 부풀린 것도 있어 looks_fake()
    로는 못 잡는다. 원본이 섞여 있을 수 있어 1년 넘었거나 열린 이슈가 있는 것은 남긴다.
    """
    groups = {}
    for repo, age_days in repos:
        desc = " ".join((repo.get("description") or "").lower().split())
        if len(desc) >= 30:
            groups.setdefault(desc[:60], []).append((repo, age_days))
    clones = set()
    for members in groups.values():
        if len({r["full_name"].split("/")[0].lower() for r, _ in members}) >= 3:
            clones |= {r["full_name"] for r, age in members
                       if age <= 365 and not r.get("open_issues_count", 0)}
    return clones


# 수집용 시드 쿼리 (GitHub Search q에 던질 topic) — 풀 실행 시 사용
SEED_TOPICS = [
    "llm", "large-language-models", "ai-agents", "agentic", "rag",
    "transformers", "fine-tuning", "lora", "multimodal", "vision-language-model",
    "computer-vision", "diffusion-models", "stable-diffusion", "object-detection",
    "speech-recognition", "text-to-speech", "nlp", "reinforcement-learning",
    "code-generation", "copilot", "robotics", "embodied-ai",
    "mlops", "model-serving", "llm-evaluation", "quantization",
    "mcp", "mcp-server", "web-scraping", "browser-automation", "prompt-engineering",
    "machine-learning", "deep-learning", "generative-ai",
    # AI 보안 시드 — 신규 보안 repo 수집용
    "ai-security", "llm-security", "prompt-injection", "ai-red-teaming",
    "adversarial-machine-learning", "supply-chain-security", "mcp-security", "ai-safety",
    # 하네스 니치 시드 — 검증코어(할루신·가드레일·옵저버빌리티)·라우팅·컨텍스트 관리 repo 수집용
    "hallucination-detection", "guardrails", "llm-observability", "llm-gateway",
    "semantic-router", "prompt-optimization", "structured-output", "agent-memory",
    # CAD 시드
    "cad", "parametric-cad", "parametric-modeling", "computer-aided-design", "text-to-cad",
    "cad-automation", "opencascade", "brep", "nurbs", "openscad", "freecad", "cadquery",
    "build123d", "solidworks", "fusion360", "autocad", "dxf", "dwg", "bim", "ifc",
    "revit", "grasshopper", "rhino3d", "sketchup",
    # 3D 모델링 시드 — "3d"·"mesh"·"stl"·"sdf" 는 게임 엔진·네트워크·C++ 가 섞여서 뺐다
    "3d-modeling", "3d-models", "3d-printing", "3d-reconstruction", "3d-generation",
    "text-to-3d", "image-to-3d", "gaussian-splatting", "photogrammetry", "point-cloud",
    "mesh-processing", "mesh-generation", "geometry-processing", "blender", "blender-addon",
]

# 이름·설명 문구 검색 — 토픽을 안 단 CAD·3D repo 수집용. 검색이 느슨해서(CAD → caddy·cadvisor)
# classify 결과가 DESIGN_CATEGORIES 인 것만 받는다.
SEED_PHRASES = [
    "CAD", "SolidWorks", "FreeCAD", "OpenSCAD", "AutoCAD", "STEP files",
    "3D modeling", "3D printing", "3D reconstruction", "3D generation",
    "gaussian splatting", "mesh generation", "point cloud", "Blender",
]
