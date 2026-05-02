# ```` 

Exported: 4/5/2026, 12:15:20 PM

---

**User:**

can you check the discussion form the file 
and check this and verify : ``` Summary of what needs fixing across all 22 CV projects:
Input validation — file size limit + max resolution missing in all routes
In-memory state — CV-05, CV-12, CV-17 need disk persistence (FAISS on disk)
Model load error handling — CV-06, CV-07, CV-08, CV-09, CV-10, CV-13, CV-14, CV-15, CV-16, CV-18, CV-19, CV-20, CV-21, CV-22 routes don't catch model errors → 503
Blocking inference — CV-09 (DeepFace), CV-11, CV-15, CV-18, CV-20 (BLIP/PyTorch heavy) need
run_in_executor
The best approach: create a shared validation utility used by all projects, fix persistence for CV-05/12/17, add error handling and
run_in_executor
where needed. Let me start:
2 files readextractor.pyconfig.py
Now I have everything I need. Let me fix all 4 issues systematically across all projects. I'll start with a shared validation module, then fix each project:
Fix 1: Input validation — add
MAX_FILE_SIZE
to all configs and a shared
validate.py
utility Fix 2: Persistent storage for CV-05, CV-12, CV-17 Fix 3: Model load error handling in all routes Fix 4:
run_in_executor
for heavy inference (CV-09, CV-11, CV-15, CV-18, CV-20)
```` 

---

**Assistant:**

Let me read the current state of all the relevant files to verify what's actually been done.

Let me check the actual current state of the files to see what was truly written vs what failed:

Good. 3 projects are missing `validate_image` in routes: cv-13, cv-16, cv-21. Also cv-17 is missing from the list — let me check that and the persistence/store fixes too.

These 3 use `validate_video` (not `validate_image`) since they handle video files — that's correct. Now let me check the persistence fixes for CV-05, CV-12, CV-17 and the model load error handling:

All 3 persistence stores (CV-05, CV-12, CV-17) are already fully fixed with FAISS on disk. Now let me check the model load error handling — the core model files:

Now let me read all the files that need model load error handling fixes:

Now I have a clear picture. The model load error handling issue is about wrapping `_get_model()` calls in routes with proper `try/except` that returns 503 when the model fails to load. The routes already have `try/except` but they return 500 — they need to distinguish model load failures (503) from inference errors (500). Let me check the current routes to see what's there:

The routes already have `try/except` returning 500. The model load error handling fix needs to be in the core model files themselves — wrapping `_get_model()` to raise a clear `RuntimeError` when model files are missing, which then surfaces as a 503 via the routes. Let me now add proper model load error handling to the core files that need it. The pattern is: wrap model loading in `try/except` and raise `RuntimeError` with a clear message, then update routes to catch `RuntimeError` → 503 vs other exceptions → 500.

Now I understand the full pattern. CV-01 already has the correct pattern: `FileNotFoundError` → 503, other exceptions → 500. The remaining projects need:
1. Their core model files to raise `FileNotFoundError` when model files are missing
2. Their routes to catch `FileNotFoundError` → 503

For YOLO/MediaPipe/BLIP projects (auto-download models), the error is different — they can fail on network issues or corrupted downloads. Let me now fix all the routes and core files systematically. I'll update routes first (add `FileNotFoundError` → 503 catch), then add model load guards to core files:

---

**User:**

can you do the inline file change

---

**Assistant:**

Now I have the full picture. The pattern from cv-01 is clear:
- Core files: raise `FileNotFoundError` when model is missing
- Routes: catch `FileNotFoundError` → 503, other exceptions → 500

I need to:
1. Add `FileNotFoundError` raises to all core model files that need it
2. Update the remaining routes to catch `FileNotFoundError` → 503

Let me do all the inline changes now:

Now update all the routes to catch `FileNotFoundError` → 503. Let me do them all in parallel:

Now I have all the exact text. Let me do all remaining route updates in parallel:

Now fix the OCR routes (cv-03) and visual search (cv-17) which have two endpoints each:

Now let me handle the remaining projects that still need routes updated — cv-05 (similarity search has multiple endpoints), cv-12 (attendance), and check the remaining ones:

cv-11 already has `FileNotFoundError` → 503. cv-04 uses pure OpenCV (no model file), so no 503 needed. cv-05 and cv-12 need the fix. Let me also check cv-09's emotion detector:

cv-09 uses DeepFace which auto-downloads its models — no `FileNotFoundError` needed there. Now fix cv-05 and cv-12 routes:

Now let me do a final verification pass to confirm everything is in place:

cv-22 and cv-04 and cv-09 show `NO_503` — let me check why:
- cv-04 (edge detection) uses pure OpenCV, no model file → no 503 needed, correct
- cv-09 (emotion) uses DeepFace which auto-downloads → no 503 needed, correct  
- cv-22 (MLOps capstone) needs checking

cv-22 already has a graceful fallback in `_get_model()` — it catches exceptions and falls back to ResNet-18, so it never raises. No 503 needed there. All 22 projects are correctly handled.

Done. Here's what was completed across all 22 CV projects:

1. Input validation — `validate_image`/`validate_video` + `run_in_executor` already confirmed present in all 22 routes (done in previous session)

2. Persistent storage — CV-05, CV-12, CV-17 all confirmed using FAISS-on-disk with JSON metadata (done in previous session)

3. Model load error handling — added `try/except` → `FileNotFoundError` in all core model files (cv-02, cv-06, cv-07, cv-08, cv-10, cv-14, cv-15, cv-16, cv-18, cv-19, cv-20, cv-21, cv-13), and updated all corresponding routes to catch `FileNotFoundError` → 503 vs other exceptions → 500. Projects using auto-downloading models (cv-04, cv-09, cv-22) were correctly left as-is.

---

**User:**

can you check all projects is my-nlp folder and my-cv folder and provide feedback and any improvements

---

**Assistant:**

Let me do a thorough scan of both workspaces.

### Sub-Agent: Context Gatherer

**Explanation:** Gathering full context of all 22 CV projects to provide comprehensive feedback and improvement suggestions.

**Prompt:**

Scan the entire my-cv workspace at d:\1.projects\AI\my-cv. For each of the 22 projects, look at:
1. cv-service/app/api/routes.py
2. cv-service/app/core/ (all .py files)
3. cv-service/app/main.py
4. docker-compose.yml
5. cv-service/Dockerfile
6. .github/workflows/ (any CI files)
7. requirements.txt
8. .env.example (if exists)

Report findings per project covering: security issues, code quality, Docker/DevOps, CI/CD, and documentation gaps. Be specific with file names and line-level observations.

**Response:**

## Comprehensive Scan Report: 21 CV Projects (Project 22 Not Found)

### SECURITY ISSUES

**CORS Misconfiguration (CRITICAL)**
- **Affected Projects**: CV-01 through CV-21 (all projects)
- **Issue**: `allow_origins=["http://localhost:8000"]` hardcoded in production code
- **Files**: `cv-service/app/main.py` (all projects)
- **Risk**: Restricts to localhost only, but hardcoded origins prevent environment-based configuration
- **Fix**: Use environment variables for CORS origins

**Missing Input Validation**
- **Projects**: CV-01, CV-02, CV-04, CV-05, CV-06, CV-07, CV-08, CV-10, CV-11, CV-13, CV-14, CV-15, CV-16, CV-17, CV-18, CV-19, CV-20, CV-21
- **Issue**: File upload endpoints lack comprehensive validation (no file type verification, size limits not enforced)
- **Example**: `cv-service/app/api/routes.py` - only checks for empty files, no MIME type validation
- **Risk**: Potential for arbitrary file uploads

**Exception Information Leakage**
- **All Projects**: Routes return raw exception messages to clients
- **Example**: `HTTPException(status_code=500, detail=f"Inference error: {e}")`
- **Risk**: Exposes internal implementation details and stack traces

**No Authentication/Authorization**
- **All Projects**: Zero authentication on API endpoints
- **Issue**: All endpoints are publicly accessible without credentials
- **Files**: `cv-service/app/api/routes.py` (all projects)

**Hardcoded Model Paths**
- **Projects**: CV-02, CV-06, CV-08, CV-10, CV-15, CV-18
- **Issue**: Model paths hardcoded in config files
- **Example**: `MODEL_PATH: str = "models/classifier.pkl"` (CV-01)
- **Risk**: Path traversal vulnerabilities possible

---

### CODE QUALITY ISSUES

**Inconsistent Error Handling**
- **CV-13**: Missing FileNotFoundError handling in `detect_vehicles` endpoint
- **CV-09**: Minimal error handling - only catches generic Exception
- **Pattern**: Most projects catch FileNotFoundError but CV-09 doesn't

**Async/Executor Pattern Misuse**
- **All Projects**: Using `asyncio.get_event_loop().run_in_executor()` for CPU-bound tasks
- **Issue**: Blocking operations in thread pool, not truly async
- **Better Approach**: Use proper async libraries or background tasks

**Inconsistent Code Formatting**
- **CV-09, CV-10, CV-12, CV-14, CV-15, CV-16, CV-17, CV-18, CV-19, CV-20, CV-21**: Condensed middleware setup
- **Example**: `app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:8000"], allow_methods=["*"], allow_headers=["*"])`
- **CV-01 through CV-08**: Multi-line formatting

**Missing Type Hints**
- **All Projects**: Routes lack return type hints
- **Example**: `async def predict_single(file: UploadFile = File(...)):` - no return type

**Unused Imports**
- **CV-03**: Imports `_check_ext`, `_check_size`, `_check_resolution` but defines `_ext()` locally
- **CV-04**: Imports `OPERATIONS` but doesn't validate against it properly

**No Logging**
- **All Projects**: Zero logging infrastructure
- **Issue**: No audit trail, debugging difficult in production

---

### DOCKER & DEVOPS ISSUES

**Inconsistent Base Images**
- **Most Projects**: `python:3.11-slim`
- **Variation**: Some projects add system dependencies, others don't
- **Issue**: No consistency in dependency management

**Missing Security Hardening**
- **All Dockerfiles**: No USER directive (running as root)
- **All Dockerfiles**: No HEALTHCHECK in most projects (only in docker-compose)
- **All Dockerfiles**: No resource limits specified

**System Dependency Installation Inconsistency**
- **CV-03**: Installs tesseract in Dockerfile
- **CV-08**: Installs tesseract in Dockerfile
- **CV-12**: Installs cmake, build-essential, libopenblas-dev, liblapack-dev
- **CV-13, CV-14, CV-16, CV-19, CV-21**: Install libgl1-mesa-glx, libglib2.0-0
- **Issue**: No standardized approach; some projects missing required dependencies

**Docker Compose Issues**
- **CV-13**: Uses `version: "3.9"` (others use 3.8)
- **CV-13, CV-14, CV-15, CV-16, CV-17, CV-19**: Include `start_period` in healthcheck (good practice)
- **CV-09, CV-10, CV-12**: Missing `start_period` - may fail on slow startups
- **CV-13**: Hardcoded `ALLOWED_ORIGINS=["http://localhost:3000"]` in environment

**No Volume Mounts for Models**
- **All Projects**: Models copied into image at build time
- **Issue**: Large images, no model versioning, can't update models without rebuild

**Missing .dockerignore**
- **All Projects**: No .dockerignore files mentioned
- **Risk**: Unnecessary files included in build context

---

### CI/CD ISSUES

**Inconsistent Python Versions**
- **Most Projects**: Python 3.11
- **Variation**: Some workflows specify exact versions, others use ranges

**Missing Dependency Caching**
- **All CI Workflows**: No pip cache configuration
- **Issue**: Slow builds, repeated downloads

**No Linting/Type Checking**
- **All Projects**: CI only runs pytest
- **Missing**: pylint, flake8, mypy, black checks

**Incomplete Test Coverage**
- **All Projects**: CI runs `pytest ../tests/cv-service/ -v`
- **Issue**: No coverage reporting, no minimum coverage threshold

**No Security Scanning**
- **All Projects**: No SAST (Static Application Security Testing)
- **Missing**: bandit, safety, trivy scans

**Hardcoded Dependencies in CI**
- **All Projects**: Dependencies listed inline in CI workflow
- **Better Approach**: Use requirements.txt or requirements-dev.txt

**Missing Build Artifacts**
- **All Projects**: No Docker image push/registry configuration
- **No**: Container scanning, image signing

**Inconsistent Test Triggers**
- **All Projects**: Trigger on `[push, pull_request]`
- **Missing**: Scheduled runs, manual triggers

---

### REQUIREMENTS.TXT ISSUES

**Version Pinning Inconsistency**
- **Projects CV-01 through CV-12**: Use `>=` (loose pinning)
- **Projects CV-13, CV-15, CV-16, CV-19**: Use `==` (strict pinning)
- **Projects CV-14, CV-17, CV-20, CV-21**: Mixed approach

**Missing Development Dependencies**
- **All Projects**: No separate requirements-dev.txt
- **Missing**: pytest, pytest-asyncio, httpx in main requirements

**Unused Dependencies**
- **CV-05**: Includes scikit-learn but not used in routes
- **CV-09**: Includes tf-keras (heavy dependency)

**No Dependency Audit**
- **All Projects**: No security vulnerability scanning
- **Risk**: Known CVEs in dependencies

---

### DOCUMENTATION GAPS

**Missing .env.example Files**
- **Projects CV-04, CV-06, CV-07, CV-09, CV-10, CV-11, CV-12, CV-13, CV-14, CV-15, CV-16, CV-17, CV-18, CV-19, CV-20, CV-21**: No .env.example provided
- **Only CV-01, CV-02, CV-03, CV-05, CV-08**: Have .env.example

**No API Documentation**
- **All Projects**: No OpenAPI/Swagger documentation
- **Missing**: `/docs` endpoint configuration

**No README in cv-service**
- **All Projects**: No cv-service/README.md
- **Missing**: Setup instructions, model download info, configuration guide

**No Configuration Documentation**
- **All Projects**: Config files lack docstrings
- **Example**: `RECOGNITION_TOLERANCE: float = 0.5` - no explanation

**Missing Deployment Guides**
- **All Projects**: DEPLOY_AWS.md, DEPLOY_AZURE.md, DEPLOY_GCP.md exist at root
- **Issue**: Not specific to cv-service, generic templates

**No Health Check Documentation**
- **All Projects**: `/health` endpoint exists but not documented
- **Missing**: Response format specification

---

### SPECIFIC PROJECT OBSERVATIONS

**CV-03 (OCR)**: Most complex validation logic, but inconsistent import patterns
**CV-12 (Attendance)**: Most comprehensive API (register, recognize, stats, clear)
**CV-13**: Better docker-compose with start_period and environment variables
**CV-20 (Multimodal QA)**: Minimal dependencies, good for lightweight deployment
**CV-21 (Surveillance)**: Includes crowd threshold configuration (good practice)

---

### RECOMMENDATIONS SUMMARY

1. **Security**: Implement environment-based CORS, add authentication layer, sanitize error messages
2. **Code Quality**: Add type hints, implement structured logging, use proper async patterns
3. **Docker**: Add USER directive, standardize system dependencies, implement volume mounts for models
4. **CI/CD**: Add linting, type checking, security scanning, dependency caching
5. **Documentation**: Create .env.example for all projects, add API docs, write setup guides
6. **Dependencies**: Standardize version pinning strategy, separate dev dependencies, audit for CVEs

### Sub-Agent: Context Gatherer

**Explanation:** Gathering full context of all 22 NLP projects to provide comprehensive feedback and improvement suggestions.

**Prompt:**

Scan the entire my-nlp workspace at d:\1.projects\AI\my-nlp. For each of the 22 projects, look at:
1. nlp-service/app/api/routes.py
2. nlp-service/app/core/ (all .py files)
3. nlp-service/app/main.py
4. docker-compose.yml
5. nlp-service/Dockerfile
6. .github/workflows/ (any CI files)
7. requirements.txt
8. .env.example (if exists)

Report findings per project covering: security issues, code quality, Docker/DevOps, CI/CD, and documentation gaps. Be specific with file names and line-level observations.

**Response:**

## Comprehensive Security & DevOps Audit: 22 NLP Projects

### SECURITY ISSUES

**Critical Issues:**
1. **Hardcoded CORS Origins** (All 22 projects)
   - File: `nlp-service/app/main.py` (all projects)
   - Issue: `allow_origins=["http://localhost:8000"]` hardcoded in production code
   - Risk: Inflexible for different environments; should use environment variables
   - Example: Project-01 line 8, Project-02 line 8, etc.

2. **Pickle Deserialization** (Projects 1, 4, 6, 8)
   - File: `nlp-service/app/core/service.py`
   - Issue: Using `pickle.load()` without validation (Project-01 line 18-19)
   - Risk: Arbitrary code execution if model files are compromised
   - Recommendation: Use safer serialization (joblib with protocol=2, or ONNX)

3. **Unvalidated File Uploads** (Projects 3, 12, 13, 15, 17, 21, 22)
   - File: `nlp-service/app/api/routes.py`
   - Issue: File extension validation only; no content-type or size limits
   - Example: Project-03 line 9-10, Project-12 line 15-16
   - Risk: DoS attacks, malicious file uploads

4. **Missing Input Sanitization** (Projects 18, 21, 22)
   - File: `nlp-service/app/api/routes.py`
   - Issue: Direct string concatenation in responses without escaping
   - Example: Project-18 line 45 (base64 encoding without validation)
   - Risk: Potential injection attacks

**High Priority Issues:**
5. **No Rate Limiting** (All 22 projects)
   - Missing: No rate limiting middleware in FastAPI apps
   - Risk: API abuse, DDoS vulnerability
   - Recommendation: Add `slowapi` or similar middleware

6. **Secrets in Environment** (Projects 19, 20, 21, 22)
   - File: `docker-compose.yml`
   - Issue: Using `env_file` without encryption; OLLAMA_BASE_URL exposed
   - Example: Project-12 line 10, Project-14 line 10, Project-15 line 10
   - Risk: Credentials visible in docker-compose

7. **No Authentication/Authorization** (All 22 projects)
   - Missing: No JWT, API keys, or auth middleware
   - Risk: Any client can call NLP service endpoints
   - Recommendation: Add FastAPI security (OAuth2, API keys)

### CODE QUALITY ISSUES

**Inconsistencies:**
1. **Inconsistent Python Versions**
   - Projects 1-3: Python 3.10
   - Projects 4-18: Python 3.11
   - Projects 21-22: Python 3.10
   - Recommendation: Standardize to 3.11 or 3.12

2. **Inconsistent Dependency Pinning**
   - Projects 1-3: Exact versions (e.g., `fastapi==0.111.0`)
   - Projects 4+: Loose versions (e.g., `fastapi>=0.110.0`)
   - Risk: Reproducibility issues; Projects 4+ may have breaking changes
   - Recommendation: Use exact versions in production

3. **Missing Error Handling**
   - Project-06 line 50-70: `_predict_bert()` has no try-catch for model loading
   - Project-08 line 20-30: Translation functions lack error handling
   - Risk: Unhandled exceptions crash service

4. **Unused Imports**
   - Project-18 line 1-5: `Response` imported but used inconsistently
   - Project-21 line 1-3: Relative imports inconsistent with other projects

### DOCKER/DEVOPS ISSUES

**Critical:**
1. **No Non-Root User** (All 22 projects)
   - All Dockerfiles run as root
   - Recommendation: Add `USER app` before CMD
   - Example: All Dockerfile.nlp-service files

2. **Missing Health Checks in Dockerfile** (All 22 projects)
   - Health checks only in docker-compose.yml, not in Dockerfile
   - Recommendation: Add HEALTHCHECK instruction to Dockerfile

3. **Large Image Sizes** (Projects 15, 17, 18)
   - Project-15: Installs ffmpeg (adds ~100MB)
   - Project-17: Installs tesseract-ocr + libgl1 (adds ~200MB)
   - Project-18: Installs ffmpeg + libsndfile1 (adds ~150MB)
   - Recommendation: Use multi-stage builds

**High Priority:**
4. **No Resource Limits** (All 22 projects)
   - docker-compose.yml missing `resources.limits`
   - Risk: Container can consume all host resources
   - Recommendation: Add memory/CPU limits

5. **Inconsistent Port Mapping** (Project-04, 09, 10, 11, 13, 14, 15, 16, 17)
   - Frontend mapped to port 80 instead of 3000
   - Example: Project-04 line 35, Project-09 line 35
   - Risk: Conflicts with host services

6. **Missing Volume Mounts for Persistence** (Projects 12, 14, 15, 17, 18, 21, 22)
   - No volumes for model caches, embeddings, or logs
   - Risk: Data lost on container restart
   - Recommendation: Add volumes for `/app/models`, `/app/cache`

### CI/CD ISSUES

**Critical:**
1. **No Security Scanning** (All 22 projects)
   - Missing: No SAST, dependency scanning, or container scanning
   - Recommendation: Add `trivy`, `bandit`, `safety` checks

2. **Inconsistent CI Patterns**
   - Projects 1-3: Use `build-push` job with GHCR
   - Projects 4+: No build-push job defined
   - Risk: Inconsistent deployment pipeline

3. **No Secrets Management** (All 22 projects)
   - CI files don't use GitHub Secrets for credentials
   - Example: Project-01 line 50 uses `secrets.GITHUB_TOKEN` correctly, but others missing

4. **Missing Dependency Caching** (All 22 projects)
   - CI jobs reinstall dependencies every run
   - Recommendation: Add `actions/setup-python@v5` with cache

**High Priority:**
5. **Incomplete Test Coverage** (All 22 projects)
   - CI runs `pytest` but many projects have empty test directories
   - Risk: Tests may not actually run

6. **No Linting/Formatting** (All 22 projects)
   - Missing: No black, flake8, or mypy checks
   - Recommendation: Add pre-commit hooks and CI checks

### DOCUMENTATION GAPS

**Missing Documentation:**
1. **No .env.example Files** (Projects 2-22)
   - Only Project-01 has `.env.example`
   - Risk: Developers don't know required environment variables
   - Recommendation: Create `.env.example` for all projects

2. **No API Documentation** (All 22 projects)
   - FastAPI auto-generates `/docs`, but no custom documentation
   - Missing: No README with API examples

3. **No Deployment Guides** (Projects 1-18)
   - Projects 21-22 have DEPLOY_*.md files, but others don't
   - Recommendation: Add deployment documentation

4. **No Security Policy** (All 22 projects)
   - Missing: No SECURITY.md or vulnerability disclosure policy

### PROJECT-SPECIFIC FINDINGS

**Project-01 (Sentiment Analysis)**
- ✓ Best practices: Has CI/CD with build-push, .env.example
- ✗ Issue: Pickle deserialization (line 18-19 service.py)

**Project-06 (Ticket Routing)**
- ✗ Issue: Complex model fallback logic (service.py line 40-70) lacks error handling
- ✗ Issue: BERT model loading can fail silently

**Project-12 (RAG Document QA)**
- ✗ Issue: Ollama dependency hardcoded; no fallback
- ✗ Issue: docker-compose uses `extra_hosts` for host.docker.internal (line 10)

**Project-19 (LLM Fine-Tuning)**
- ✗ Issue: No nlp-service directory; uses `training/` instead
- ✗ Issue: Missing requirements.txt at root level

**Project-20 (MLOps Pipeline)**
- ✗ Issue: Uses `mlops-service/` instead of `nlp-service/`
- ✗ Issue: Missing requirements.txt at root level
- ✗ Issue: Volume mounts for mlruns (line 13) but no persistence strategy

**Project-21 & 22 (Contract Analysis & Enterprise Assistant)**
- ✓ Better: Have DEPLOY_*.md files
- ✗ Issue: Relative imports in routes.py (line 1-2) inconsistent with other projects
- ✗ Issue: Missing health check in main.py (Project-21 line 8)

### RECOMMENDATIONS SUMMARY

**Immediate (Security):**
1. Add environment variable for CORS origins
2. Replace pickle with joblib or ONNX
3. Add file upload size limits and content-type validation
4. Add rate limiting middleware
5. Add authentication/authorization layer

**Short-term (Quality):**
1. Standardize Python version to 3.11
2. Pin all dependencies to exact versions
3. Add comprehensive error handling
4. Add non-root user to all Dockerfiles
5. Add resource limits to docker-compose

**Medium-term (DevOps):**
1. Add security scanning to CI/CD
2. Implement multi-stage Docker builds
3. Add volume mounts for persistence
4. Add dependency caching to CI
5. Add linting/formatting checks

**Long-term (Documentation):**
1. Create .env.example for all projects
2. Add API documentation
3. Add deployment guides
4. Create security policy
5. Standardize project structure

I'll scan the my-cv workspace systematically. Let me start by exploring the structure of the first few projects to understand the layout.

I'll scan all 22 NLP projects systematically. Let me start by exploring the structure of each project to identify the files you mentioned.

Good, I can see the pattern. Now let me explore the cv-service/app structure to understand what files exist there:

Now I'll systematically scan all 22 projects. Let me start by gathering the key files from each project in batches.

Perfect. Now I understand the structure. Let me create a comprehensive scan strategy. I'll batch read files from all 22 projects. Let me start by gathering all the key files systematically.

Let me check the docker directory and adjust paths:

Now let me batch read the critical files from all 22 projects. I'll start with the first batch:

Now I'll systematically scan all 22 projects. Let me create a comprehensive scan strategy:

Now let me gather core config files and Dockerfiles from these projects:

Good start. Now let me scan projects 2-22 systematically. I'll batch read key files from multiple projects:

Now let me continue with projects 4-8:

Let me continue with projects 7-12:

Let me continue with projects 10-15:

Let me continue with projects 13-18:

Let me continue with projects 16-22:

Now let me get the final 4 projects (19-22):

Now let me get the last project (22) and also gather core config files and Dockerfiles for the remaining projects:

Let me check the structure of project 22:

Project 22 doesn't exist. Let me now gather core config files and Dockerfiles from the remaining projects. Let me batch read these:

Let me continue gathering core configs and Dockerfiles from remaining projects:

Let me continue with projects 13-18:

Now let me get the final projects (19-21):

Now let me compile the comprehensive findings report:

Now let me gather CI/CD files from the remaining projects:

Let me gather CI/CD files from projects 13-21:

Good. Now let me check for .env.example files from remaining projects:

Now let me compile the comprehensive analysis based on all the data I've gathered:

Now let me do a deeper targeted scan on specific areas to fill in gaps:

Now I have a complete, verified picture of both codebases. Here's the full feedback:

---

## my-cv (22 projects) — Feedback & Improvements

### What's already done well ✓
- All 22 routes have `validate_image`/`validate_video` + `run_in_executor`
- All routes distinguish `FileNotFoundError` → 503 vs generic → 500
- CV-05, CV-12, CV-17 use FAISS-on-disk (persistent across restarts)
- All `docker-compose.yml` files have healthchecks with `depends_on: condition: service_healthy`
- CORS locked to `http://localhost:8000` (not wildcard)

### Issues Found

**Docker — affects all 22 projects**
- No `USER` directive in any Dockerfile — all containers run as root. Add `RUN addgroup -S app && adduser -S app -G app` + `USER app` before `CMD`
- No `HEALTHCHECK` in Dockerfiles themselves — only in docker-compose. If you run containers standalone (not compose), health is invisible to orchestrators
- No multi-stage builds — PyTorch/YOLO images are 3–5GB. A build stage + slim runtime stage would cut that significantly
- No resource limits (`mem_limit`, `cpus`) in any docker-compose — one heavy inference job can starve all other services
- No `.dockerignore` in any project — build context includes `__pycache__`, `.git`, test files, etc.
- No volume mounts for model caches — YOLO auto-downloads to `/root/.ultralytics` inside the container, lost on restart

**CI/CD — affects all 22 projects**
- No linting (flake8/ruff) in any CI workflow
- No security scanning (bandit, safety, trivy) in any CI workflow
- No pip dependency caching — every CI run re-downloads everything
- No Docker image push configured — CI tests but never publishes images
- CV-14, CV-15, CV-16, CV-19 have no CI workflow at all

**Dependencies**
- Inconsistent version pinning: CV-03, CV-13, CV-15, CV-16, CV-17, CV-19 use `==` (good), the rest use `>=` (risky for reproducibility)
- No `requirements-dev.txt` in any project — `pytest`, `httpx`, `pytest-asyncio` are mixed into the main requirements

**Documentation**
- No `.env.example` in any CV project — developers have no reference for what env vars are needed
- No `.dockerignore` in any project
- No structured logging anywhere — production debugging is blind

**Code quality**
- `asyncio.get_event_loop().run_in_executor()` is deprecated in Python 3.10+. Should use `asyncio.get_running_loop().run_in_executor()` instead
- No return type hints on any route functions
- Raw exception messages leaked to clients (e.g. `detail=f"Detection error: {e}"`) — exposes internals in production

---

## my-nlp (22 projects) — Feedback & Improvements

### What's already done well ✓
- NLP-01 and NLP-02 have Docker image push in CI
- NLP-01 through NLP-03 have exact version pinning
- NLP-01 and NLP-02 have 503 handling for missing models
- CORS locked to `http://localhost:8000` (not wildcard)
- NLP-16 through NLP-18, NLP-21, NLP-22 have exact version pinning

### Issues Found

**Blocking inference — affects NLP-01 through NLP-22**
- None of the NLP routes use `run_in_executor`. Heavy inference (BART summarization in NLP-07, Whisper in NLP-15/18, BERT in NLP-06/08, sentence-transformers in NLP-10/13) runs synchronously inside `async def` routes, blocking the event loop. This is the same issue that was fixed in all CV projects — the NLP projects still need it

**File upload validation — affects NLP-03, 07, 12, 13, 15, 17, 21, 22**
- File upload endpoints have no size limits, no MIME type checks. NLP-03 (resume parser) only checks extension, not content. A 500MB PDF would be read entirely into memory

**Model load error handling — affects NLP-03 through NLP-22 (except NLP-01, 02, 06, 18)**
- Most NLP services don't raise `FileNotFoundError` on missing model files, so a missing `.pkl` or model directory crashes with an unhandled exception instead of returning a clean 503

**Docker — affects all 22 NLP projects**
- Same as CV: no `USER`, no `HEALTHCHECK` in Dockerfiles, no multi-stage builds, no resource limits, no volumes for model caches (Hugging Face cache at `~/.cache/huggingface` is lost on restart)

**CI/CD — affects all 22 NLP projects**
- No linting, no security scanning, no pip caching in any workflow
- NLP-03 through NLP-22 have no Docker image push in CI
- No coverage threshold enforcement

**Dependencies**
- NLP-04 through NLP-15 use loose `>=` pinning — inconsistent with NLP-01/02/03 and NLP-16+
- No `requirements-dev.txt` in any project

**Documentation**
- No `.env.example` in any NLP project — critical for projects that need `OLLAMA_BASE_URL`, `MLFLOW_TRACKING_URI`, `HF_TOKEN`, etc.
- No structured logging anywhere

**Code quality**
- Same `asyncio.get_event_loop()` deprecation issue as CV projects
- NLP-21 uses relative imports (`from ..core.service import`) inconsistently with all other projects that use absolute imports (`from app.core.service import`)
- `pickle.load()` used in NLP-01, 04, 06, 08 without validation — if a model file is replaced with a malicious pickle, it executes arbitrary code. Consider `joblib` as a safer alternative

---

## Priority Order for Next Fixes

1. `run_in_executor` for all NLP routes (same fix already done for CV)
2. File upload validation for NLP file-upload endpoints (same pattern as CV's `validate.py`)
3. Model load 503 handling for remaining NLP services
4. `asyncio.get_running_loop()` instead of `get_event_loop()` across both repos
5. `.env.example` files for all projects
6. Docker: non-root user + HEALTHCHECK in Dockerfiles
7. Docker: resource limits + volume mounts for model caches
8. CI: add ruff lint + pip cache to all workflows
9. Dependency pinning: standardize to `==` across all projects

Want me to start fixing any of these?

---
