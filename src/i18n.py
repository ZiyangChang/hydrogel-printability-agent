from __future__ import annotations

from typing import Any


TEXTS: dict[str, dict[str, Any]] = {
    "zh": {
        "app": {
            "name": "水凝胶可打印性智能体",
            "short_name": "水凝胶智能体",
            "subtitle": "面向水凝胶挤出式3D打印的实验探索辅助工具",
        },
        "nav": {
            "home": "首页",
            "target_matching": "目标与材料匹配",
            "material_suitability": "材料适配判断",
            "literature_cases": "文献案例",
            "label_matrix": "标签矩阵分析",
            "rheology": "流变诊断",
            "case_library": "案例库",
        },
        "top_nav": {
            "home": "首页",
            "knowledge_base": "知识库",
            "rheology": "流变分析",
            "cases": "案例",
            "about": "关于",
        },
        "common": {
            "language_switch": "语言",
            "language_option_zh": "中",
            "language_option_en": "EN",
            "run_analysis": "开始分析",
            "save": "保存",
            "search": "检索",
            "upload_optional": "可选上传 CSV",
            "use_example_data": "加载示例数据",
            "ready": "已就绪",
            "pending": "待完成",
            "none": "暂无",
            "not_filled": "尚未填写",
            "top_k": "返回条数",
            "keywords": "关键词",
            "notes": "备注",
            "brand_name": "水凝胶可打印性智能体",
        },
        "sidebar": {
            "caption": "规则与案例驱动的水凝胶打印探索工具",
            "current_material": "当前材料",
            "readiness": "关键模块状态",
            "module": "模块",
            "status": "状态",
        },
        "home": {
            "hero_title": "面向水凝胶挤出打印的智能实验探索助手",
            "hero_subtitle": "整合目标需求解析、材料体系判断、文献案例检索、打印评价与流变分析，辅助实验人员降低软材料3D打印探索难度。",
            "start_button": "开始探索",
            "task_kicker": "你现在可以这样使用它",
            "task_title": "把打印探索拆成多个可调用 skill",
            "task_caption": "首页先展示能力入口，点击后再进入具体分析模块。",
            "cards": [
                {
                    "title": "我想打印某种结构，可以用什么材料体系？",
                    "desc": "从目标结构、精度和支撑需求出发，匹配更可能成功的材料体系与评价指标。",
                    "page": "target_matching",
                },
                {
                    "title": "我已经有一种材料，它适合我的目标吗？",
                    "desc": "基于材料名称、配方和现象描述，判断主要瓶颈、风险和下一步路径。",
                    "page": "material_suitability",
                },
                {
                    "title": "我还没有流变数据，应该先做哪些低成本测试？",
                    "desc": "优先推荐单线、堆高、挤出连续性等门槛测试，避免盲目做大范围参数扫描。",
                    "page": "material_suitability",
                },
                {
                    "title": "我有打印标签矩阵，下一步该怎么加密实验？",
                    "desc": "自动识别较优区、失败区和边界区，给出最小增量实验集。",
                    "page": "label_matrix",
                },
                {
                    "title": "我有流变数据，能帮我分析材料状态吗？",
                    "desc": "保留流动曲线、振幅扫描和触变恢复分析，并转成面向打印的诊断建议。",
                    "page": "rheology",
                },
                {
                    "title": "我想保存这次实验，供以后检索复用。",
                    "desc": "把目标、材料、标签和建议沉淀为案例，后续可做案例检索与经验复用。",
                    "page": "case_library",
                },
            ],
            "about_title": "关于",
            "about_body": "当前版本优先强调规则解释性和模块化结构，方便后续升级为 embedding 检索、向量数据库和 LLM tool-calling。",
        },
        "output": {
            "current_judgment": "当前判断",
            "basis": "判断依据",
            "next_step": "建议下一步",
            "required_data": "需要用户补充的数据",
        },
        "target_page": {
            "title": "目标与材料匹配",
            "caption": "从目标结构出发，解析关键性能需求并回推候选材料体系。",
            "target_input": "目标结构或应用描述",
            "material_keywords": "已有材料关键词（可选）",
            "complexity": "目标复杂度",
            "literature_header": "相似文献案例",
            "candidate_header": "候选材料体系",
        },
        "material_page": {
            "title": "材料适配判断",
            "caption": "判断现有材料是否适合目标，并明确先做门槛测试、补流变还是继续参数扫描。",
            "material_name": "材料名称",
            "formulation": "配方描述",
            "observation": "当前现象描述",
            "target_input": "目标结构或应用",
            "existing_rheology": "是否已有流变数据线索",
            "planner_header": "推荐下一轮最小实验集",
            "gate_header": "低成本门槛测试",
        },
        "literature_page": {
            "title": "文献案例",
            "caption": "基于目标和材料关键词做规则检索，快速定位相似案例。",
            "target_keywords": "目标关键词",
            "material_keywords": "材料关键词",
            "results_header": "检索结果",
            "experiment_header": "用户实验案例参考",
        },
        "matrix_page": {
            "title": "标签矩阵生成与可打印窗口识别",
            "caption": "输入离散单道实验记录，自动生成气压-速度标签矩阵。",
            "needle_header": "针尖出丝前置筛查",
            "needle_caption": "先判断材料在给定压力下能否稳定连续出丝，再决定是否进入单道沉积测试。",
            "needle_upload_header": "针尖出丝输入建议",
            "needle_upload_body": "推荐列名：`pressure_MPa`、`observation`、`note`。`observation` 可直接填写自然语言现象，如“滴状间断”“液滴带拖尾”“连续较均匀”“非常快且偏粗”。",
            "needle_example_header": "针尖出丝示例数据",
            "needle_table_header": "标准化后的针尖出丝标签",
            "guide_title": "先做什么实验，上传什么表",
            "guide_body": "先做单道打印实验。在固定喷嘴、材料配方和环境条件下，改变气压与打印速度，观察每条线的连续性和成形质量。上传表格至少包含气压、打印速度、标签三列。",
            "label_guide": "标签建议",
            "download_template": "下载示例模板 CSV",
            "example_header": "示例输入数据",
            "example_caption": "当前示例使用 P2 矩阵反推得到的验证数据。",
            "upload_header": "上传建议",
            "upload_body": "推荐列名：`pressure_MPa`、`speed_mm_s`、`label`。标签定义按 0-3 填写即可。若同一参数点重复实验，可以保留多行记录，系统会自动取主标签生成矩阵。",
            "upload": "上传离散实验记录 CSV/XLSX",
            "pressure": "气压列",
            "speed": "速度列",
            "label": "标签列",
            "seed_table": "若未上传文件，可直接编辑下方示例实验记录。",
            "matrix_header": "重建后的标签矩阵",
            "window_header": "各气压下的可打印窗口",
            "analysis_header": "识别结果",
            "next_step_header": "建议实验方案",
            "label_0": "不连续（有断点、欠挤）",
            "label_1": "连续且较优",
            "label_2": "连续但偏粗/局部堆积",
            "label_3": "连续但锯齿/波折明显",
        },
        "rheology_page": {
            "title": "流变诊断",
            "caption": "从流动曲线、振幅扫描和触变恢复中提取参数，并翻译成面向打印探索的诊断建议。",
            "flow_curve": "流动曲线 CSV",
            "amplitude": "振幅扫描 CSV",
            "thix_stage1": "触变 stage 1 CSV",
            "thix_stage2": "触变 stage 2 CSV",
            "thix_stage3": "触变恢复 stage 3 CSV",
            "extract": "提取流变特征",
            "summary_header": "材料状态诊断",
            "params_header": "提取参数",
            "charts_header": "图表",
            "load_example_setup": "加载示例流变数据",
            "adjust_columns": "必要时手动调整检测到的列",
            "parameter_col": "参数",
            "value_col": "数值",
            "window_title": "建议测试参数",
            "window_caption": "根据当前流变状态，先从一个窄范围参数窗口开始验证，而不是直接做大范围粗扫。",
            "nozzle": "推荐喷嘴",
            "pressure": "推荐气压",
            "speed": "推荐速度",
            "priority_points": "优先测试点",
        },
        "case_page": {
            "title": "案例库",
            "caption": "浏览实验案例，并保存本轮探索结果以便后续检索复用。",
            "library_header": "案例库",
            "save_header": "保存新案例",
            "case_id": "案例编号",
            "target_desc": "目标描述",
            "material_name": "材料名称",
            "formulation": "配方",
            "observation": "观察到的现象或标签",
            "recommended_action": "本轮建议摘要",
            "save_case": "保存案例",
            "saved_success": "案例已保存到实验案例库。",
        },
    },
    "en": {
        "app": {
            "name": "Printability-Aware Hydrogel Agent",
            "short_name": "Hydrogel Agent",
            "subtitle": "An experimental exploration assistant for hydrogel extrusion 3D printing",
        },
        "nav": {
            "home": "Home",
            "target_matching": "Target & Material Matching",
            "material_suitability": "Material Suitability",
            "literature_cases": "Literature Cases",
            "label_matrix": "Label Matrix Analysis",
            "rheology": "Rheology Diagnosis",
            "case_library": "Case Library",
        },
        "top_nav": {
            "home": "Home",
            "knowledge_base": "Knowledge Base",
            "rheology": "Rheology",
            "cases": "Cases",
            "about": "About",
        },
        "common": {
            "language_switch": "Language",
            "language_option_zh": "中",
            "language_option_en": "EN",
            "run_analysis": "Run analysis",
            "save": "Save",
            "search": "Search",
            "upload_optional": "Optional CSV upload",
            "use_example_data": "Load bundled example data",
            "ready": "Ready",
            "pending": "Pending",
            "none": "None",
            "not_filled": "Not filled",
            "top_k": "Top k results",
            "keywords": "Keywords",
            "notes": "Notes",
            "brand_name": "Printability-Aware Hydrogel Agent",
        },
        "sidebar": {
            "caption": "A rule-based assistant for hydrogel printability exploration",
            "current_material": "Current material",
            "readiness": "Key module status",
            "module": "Module",
            "status": "Status",
        },
        "home": {
            "hero_title": "Printability-Aware Hydrogel Agent",
            "hero_subtitle": "An experimental exploration assistant for hydrogel extrusion 3D printing, integrating target analysis, material classification, literature cases, printability evaluation, and rheology diagnosis.",
            "start_button": "Start Exploring",
            "task_kicker": "What you can do",
            "task_title": "Turn printability exploration into callable skills",
            "task_caption": "Start from capability cards on the homepage, then jump into focused analysis modules.",
            "cards": [
                {
                    "title": "I want to print a target structure. What material systems should I try?",
                    "desc": "Map target geometry and fidelity needs to candidate material systems and evaluation metrics.",
                    "page": "target_matching",
                },
                {
                    "title": "I already have a material. Is it suitable for my target?",
                    "desc": "Use material name, formulation, and observations to identify bottlenecks, risks, and the next action.",
                    "page": "material_suitability",
                },
                {
                    "title": "I do not have rheology yet. What low-cost gate tests should I run first?",
                    "desc": "Prioritize single-line, stackability, and continuity tests before broad parameter sweeps.",
                    "page": "material_suitability",
                },
                {
                    "title": "I have a print label matrix. How should I densify the next experiments?",
                    "desc": "Detect favorable zones, failure zones, and boundary zones for local refinement.",
                    "page": "label_matrix",
                },
                {
                    "title": "I have rheology data. Can you diagnose the material state?",
                    "desc": "Keep flow curve, amplitude sweep, and thixotropy analysis, but translate them into printing advice.",
                    "page": "rheology",
                },
                {
                    "title": "I want to save this experiment for future retrieval and reuse.",
                    "desc": "Store targets, materials, labels, and recommendations as structured cases.",
                    "page": "case_library",
                },
            ],
            "about_title": "About",
            "about_body": "This version emphasizes transparent rules and modular code so it can be upgraded later to embeddings, vector retrieval, and LLM tool-calling.",
        },
        "output": {
            "current_judgment": "Current judgment",
            "basis": "Reasoning basis",
            "next_step": "Recommended next step",
            "required_data": "Additional data to request",
        },
        "target_page": {
            "title": "Target & Material Matching",
            "caption": "Start from the target structure, derive key performance requirements, and trace back candidate material systems.",
            "target_input": "Describe the target structure or application",
            "material_keywords": "Existing material keywords (optional)",
            "complexity": "Target complexity",
            "literature_header": "Similar literature cases",
            "candidate_header": "Candidate material systems",
        },
        "material_page": {
            "title": "Material Suitability",
            "caption": "Judge whether the current material fits the target and decide between gate tests, rheology, material adjustment, or parameter scans.",
            "material_name": "Material name",
            "formulation": "Formulation",
            "observation": "Observed behavior",
            "target_input": "Target structure or application",
            "existing_rheology": "Do you already have any rheology clues?",
            "planner_header": "Recommended minimal next-round experiments",
            "gate_header": "Low-cost gate tests",
        },
        "literature_page": {
            "title": "Literature Cases",
            "caption": "Use rule-based keyword retrieval to quickly locate similar literature and case examples.",
            "target_keywords": "Target keywords",
            "material_keywords": "Material keywords",
            "results_header": "Retrieved literature",
            "experiment_header": "Relevant user experiment cases",
        },
        "matrix_page": {
            "title": "Label Matrix Generation & Printable Window Detection",
            "caption": "Upload discrete single-line experiment records to generate a pressure-speed label matrix.",
            "needle_header": "Needle-extrusion prescreen",
            "needle_caption": "Judge whether the material can extrude continuously under pressure before moving into single-line deposition tests.",
            "needle_upload_header": "Needle-extrusion input tips",
            "needle_upload_body": "Recommended columns: `pressure_MPa`, `observation`, and `note`. The `observation` column can use natural-language descriptions such as droplet-like intermittent output, trailing droplets, continuous uniform extrusion, or too fast and too thick.",
            "needle_example_header": "Needle-extrusion example data",
            "needle_table_header": "Standardized needle-extrusion labels",
            "guide_title": "What to test and what to upload",
            "guide_body": "Run single-line printing first. Keep nozzle, formulation, and environment fixed, then vary pressure and print speed while observing line continuity and shape quality. The uploaded table should contain at least pressure, speed, and label columns.",
            "label_guide": "Suggested labels",
            "download_template": "Download example CSV template",
            "example_header": "Example input records",
            "example_caption": "The current example uses validation data reconstructed from the P2 matrix.",
            "upload_header": "Upload tips",
            "upload_body": "Recommended columns: `pressure_MPa`, `speed_mm_s`, and `label`. Use labels 0-3 directly. If a condition is repeated, keep multiple rows and the matrix will use the dominant label.",
            "upload": "Upload discrete experiment CSV/XLSX",
            "pressure": "Pressure column",
            "speed": "Speed column",
            "label": "Label column",
            "seed_table": "If no file is uploaded, edit the seeded experiment records below.",
            "matrix_header": "Reconstructed label matrix",
            "window_header": "Printable windows by pressure",
            "analysis_header": "Detected results",
            "next_step_header": "Suggested next experiments",
            "label_0": "Discontinuous or under-extruded",
            "label_1": "Continuous and favorable",
            "label_2": "Continuous but thick or locally accumulated",
            "label_3": "Continuous but visibly zigzag or wavy",
        },
        "rheology_page": {
            "title": "Rheology Diagnosis",
            "caption": "Extract parameters from flow curve, amplitude sweep, and thixotropy recovery, then translate them into printability guidance.",
            "flow_curve": "Flow curve CSV",
            "amplitude": "Amplitude sweep CSV",
            "thix_stage1": "Thixotropy stage 1 CSV",
            "thix_stage2": "Thixotropy stage 2 CSV",
            "thix_stage3": "Thixotropy recovery stage 3 CSV",
            "extract": "Extract rheology features",
            "summary_header": "Material-state diagnosis",
            "params_header": "Extracted parameters",
            "charts_header": "Charts",
            "load_example_setup": "Load bundled example rheology data",
            "adjust_columns": "Adjust detected columns if needed",
            "parameter_col": "Parameter",
            "value_col": "Value",
            "window_title": "Suggested test window",
            "window_caption": "Start from a narrow validation window based on the current rheology state instead of jumping into a broad coarse scan.",
            "nozzle": "Suggested nozzle",
            "pressure": "Suggested pressure",
            "speed": "Suggested speed",
            "priority_points": "Priority test points",
        },
        "case_page": {
            "title": "Case Library",
            "caption": "Browse experiment cases and save the current exploration outcome for later retrieval and reuse.",
            "library_header": "Case library",
            "save_header": "Save a new case",
            "case_id": "Case ID",
            "target_desc": "Target description",
            "material_name": "Material name",
            "formulation": "Formulation",
            "observation": "Observed behavior or labels",
            "recommended_action": "Summary of recommended action",
            "save_case": "Save case",
            "saved_success": "The case has been saved to the experiment library.",
        },
    },
}

TEXTS["zh"]["nav"]["label_matrix"] = "打印实验分析"
TEXTS["en"]["nav"]["label_matrix"] = "Printing Experiment Analysis"

TEXTS["zh"]["home"]["cards"][3]["title"] = "我有针尖出丝和单道打印记录，下一步该怎么判断窗口？"
TEXTS["zh"]["home"]["cards"][3]["desc"] = "先筛查是否具备基础可挤出性，再生成单道标签矩阵，识别可打印窗口和下一步结构验证方向。"
TEXTS["en"]["home"]["cards"][3]["title"] = "I have needle-extrusion and single-line print records. How should I judge the printing window?"
TEXTS["en"]["home"]["cards"][3]["desc"] = "Screen baseline extrudability first, then build the single-line label matrix and identify printable windows plus the next validation direction."

TEXTS["zh"]["matrix_page"]["title"] = "打印实验分析"
TEXTS["zh"]["matrix_page"]["caption"] = "整合针尖出丝前置筛查与单道标签矩阵，判断是否具备基础可挤出性，并识别单道可打印窗口。"
TEXTS["zh"]["matrix_page"]["needle_download"] = "下载针尖出丝示例 CSV"
TEXTS["zh"]["matrix_page"]["needle_upload"] = "上传针尖出丝记录 CSV/XLSX"
TEXTS["zh"]["matrix_page"]["needle_run"] = "分析针尖出丝"

TEXTS["en"]["matrix_page"]["title"] = "Printing Experiment Analysis"
TEXTS["en"]["matrix_page"]["caption"] = "Combine needle-extrusion prescreening with the single-line label matrix to judge baseline extrudability and identify printable windows."
TEXTS["en"]["matrix_page"]["needle_download"] = "Download needle-extrusion example CSV"
TEXTS["en"]["matrix_page"]["needle_upload"] = "Upload needle-extrusion CSV/XLSX"
TEXTS["en"]["matrix_page"]["needle_run"] = "Analyze needle extrusion"

TEXTS["zh"]["matrix_page"]["title"] = "打印实验分析"
TEXTS["zh"]["matrix_page"]["caption"] = "整合针尖出丝前置筛查与单道标签矩阵，判断材料是否具备基础可挤出性，并识别单道可打印窗口。"
TEXTS["zh"]["matrix_page"]["needle_header"] = "针尖出丝前置筛查"
TEXTS["zh"]["matrix_page"]["needle_upload_header"] = "针尖出丝记录建议"
TEXTS["zh"]["matrix_page"]["needle_upload_body"] = "推荐列名：`pressure_MPa`、`label`。请直接填写标签，不需要自然语言描述。标签建议统一为 E0-E4：E0 无出料 / 堵塞，E1 滴状间断，不能成丝，E2 滴状带拖尾或短暂成丝，尚不稳定，E3 连续且较均匀出丝，E4 连续但过快、过粗或过量出丝。"
TEXTS["zh"]["matrix_page"]["needle_example_header"] = "针尖出丝示例数据"
TEXTS["zh"]["matrix_page"]["needle_download"] = "下载针尖出丝示例 CSV"
TEXTS["zh"]["matrix_page"]["needle_upload"] = "上传针尖出丝记录 CSV/XLSX"
TEXTS["zh"]["matrix_page"]["needle_run"] = "识别出丝窗口"
TEXTS["zh"]["matrix_page"]["needle_window_header"] = "针尖出丝初筛结论"
TEXTS["zh"]["matrix_page"]["needle_regions_header"] = "压力区间分段"
TEXTS["zh"]["matrix_page"]["needle_plan_header"] = "下一步实验建议"
TEXTS["zh"]["matrix_page"]["needle_table_header"] = "标准化针尖出丝标签表"
TEXTS["zh"]["matrix_page"]["single_line_header"] = "单道打印标签矩阵"
TEXTS["zh"]["matrix_page"]["guide_title"] = "实验与上传建议"
TEXTS["zh"]["matrix_page"]["guide_body"] = "先开展单道打印实验，保持喷嘴、配方和环境条件不变，再扫描气压与打印速度。上传表格至少包含 pressure、speed 和 label 三列即可。"
TEXTS["zh"]["matrix_page"]["label_guide"] = "标签建议"
TEXTS["zh"]["matrix_page"]["download_template"] = "下载示例 CSV 模板"
TEXTS["zh"]["matrix_page"]["example_header"] = "单道打印示例记录"
TEXTS["zh"]["matrix_page"]["example_caption"] = "当前示例使用根据 P2 标签矩阵反推得到的验证数据。"
TEXTS["zh"]["matrix_page"]["upload_header"] = "上传建议"
TEXTS["zh"]["matrix_page"]["upload_body"] = "推荐列名：`pressure_MPa`、`speed_mm_s`、`label`。直接填写 0-3 标签即可；如果同一条件重复测试，保留多行，系统会自动采用主标签重建矩阵。"
TEXTS["zh"]["matrix_page"]["upload"] = "上传离散实验 CSV/XLSX"
TEXTS["zh"]["matrix_page"]["seed_table"] = "如果暂未上传文件，可直接在下表编辑示例记录。"
TEXTS["zh"]["matrix_page"]["matrix_header"] = "单道打印标签矩阵"
TEXTS["zh"]["matrix_page"]["window_header"] = "各气压下的可打印窗口"
TEXTS["zh"]["matrix_page"]["analysis_header"] = "识别结果"
TEXTS["zh"]["matrix_page"]["next_step_header"] = "建议实验方案"
TEXTS["zh"]["matrix_page"]["label_0"] = "不连续（有断点、欠挤）"
TEXTS["zh"]["matrix_page"]["label_1"] = "连续且较优"
TEXTS["zh"]["matrix_page"]["label_2"] = "连续但偏粗/局部堆积"
TEXTS["zh"]["matrix_page"]["label_3"] = "连续但锯齿/波折明显"

TEXTS["en"]["matrix_page"]["needle_header"] = "Needle-extrusion prescreen"
TEXTS["en"]["matrix_page"]["needle_upload_header"] = "Needle-extrusion input guide"
TEXTS["en"]["matrix_page"]["needle_upload_body"] = "Recommended columns: `pressure_MPa` and `label`. Enter labels directly rather than natural-language descriptions. Suggested labels are E0-E4: E0 no extrusion or clogging, E1 intermittent droplets that cannot form a filament, E2 droplet with tailing or a short unstable filament, E3 continuous and relatively uniform filament, E4 continuous but too fast, too thick, or over-extruded."
TEXTS["en"]["matrix_page"]["needle_example_header"] = "Needle-extrusion example data"
TEXTS["en"]["matrix_page"]["needle_download"] = "Download needle-extrusion example CSV"
TEXTS["en"]["matrix_page"]["needle_upload"] = "Upload needle-extrusion CSV/XLSX"
TEXTS["en"]["matrix_page"]["needle_run"] = "Identify extrusion window"
TEXTS["en"]["matrix_page"]["needle_window_header"] = "Needle-extrusion prescreen conclusion"
TEXTS["en"]["matrix_page"]["needle_regions_header"] = "Pressure-region interpretation"
TEXTS["en"]["matrix_page"]["needle_plan_header"] = "Recommended single-line test plan"
TEXTS["en"]["matrix_page"]["needle_table_header"] = "Standardized needle-extrusion label table"
TEXTS["en"]["matrix_page"]["single_line_header"] = "Single-line label matrix"
TEXTS["en"]["matrix_page"]["guide_title"] = "What to test and what to upload"
TEXTS["en"]["matrix_page"]["guide_body"] = "Run single-line printing first. Keep nozzle, formulation, and environment fixed, then scan pressure and print speed. The uploaded table only needs pressure, speed, and label columns."
TEXTS["en"]["matrix_page"]["example_header"] = "Single-line example records"
TEXTS["en"]["matrix_page"]["example_caption"] = "The current example uses validation data reconstructed from the P2 label matrix."
TEXTS["en"]["matrix_page"]["upload_header"] = "Upload guide"
TEXTS["en"]["matrix_page"]["upload_body"] = "Recommended columns: `pressure_MPa`, `speed_mm_s`, and `label`. Enter 0-3 labels directly. If a condition is repeated, keep multiple rows and the matrix will use the dominant label."
TEXTS["en"]["matrix_page"]["upload"] = "Upload discrete experiment CSV/XLSX"
TEXTS["en"]["matrix_page"]["seed_table"] = "If no file is uploaded, edit the seeded experiment records below."
TEXTS["en"]["matrix_page"]["matrix_header"] = "Single-line label matrix"
TEXTS["en"]["matrix_page"]["window_header"] = "Printable windows by pressure"
TEXTS["en"]["matrix_page"]["analysis_header"] = "Detected results"
TEXTS["en"]["matrix_page"]["next_step_header"] = "Suggested next experiments"
TEXTS["en"]["matrix_page"]["label_0"] = "Discontinuous or under-extruded"
TEXTS["en"]["matrix_page"]["label_1"] = "Continuous and favorable"
TEXTS["en"]["matrix_page"]["label_2"] = "Continuous but thick or locally accumulated"
TEXTS["en"]["matrix_page"]["label_3"] = "Continuous but visibly zigzag or wavy"

TEXTS["zh"]["nav"]["target_matching"] = "目标需求推断"
TEXTS["zh"]["nav"]["material_suitability"] = "材料体系分析"
TEXTS["en"]["nav"]["target_matching"] = "Target-Demand Inference"
TEXTS["en"]["nav"]["material_suitability"] = "Material-System Analysis"

TEXTS["zh"]["home"]["cards"][0]["title"] = "我有目标，还没定材料"
TEXTS["zh"]["home"]["cards"][0]["desc"] = "从目标需求库反推核心性能需求、候选材料、主要风险，以及下一步该先去哪个模块。"
TEXTS["zh"]["home"]["cards"][1]["title"] = "我有材料，想分析它是什么体系"
TEXTS["zh"]["home"]["cards"][1]["desc"] = "从材料规则库判断这个体系的基本定位、适用目标、主要短板，以及下一步该优先做什么。"
TEXTS["en"]["home"]["cards"][0]["title"] = "I have a target but not a material yet"
TEXTS["en"]["home"]["cards"][0]["desc"] = "Infer hidden requirements, candidate material systems, major risks, and the next module to open from the target side."
TEXTS["en"]["home"]["cards"][1]["title"] = "I already have a material and want to judge it"
TEXTS["en"]["home"]["cards"][1]["desc"] = "Use the material-rule library to judge where this system fits, what may be missing, and which module should come next."

TEXTS["zh"]["target_page"]["title"] = "目标需求推断"
TEXTS["zh"]["target_page"]["caption"] = "面向“我知道想做什么，但还没确定材料或验证路径”的入口：从目标出发，推断核心需求、候选材料和下一步探索方向。"
TEXTS["en"]["target_page"]["title"] = "Target-Demand Inference"
TEXTS["en"]["target_page"]["caption"] = "For users who know the target but have not decided on materials or the validation path: infer hidden requirements, candidate materials, and the next exploration direction."

TEXTS["zh"]["material_page"]["title"] = "材料体系分析"
TEXTS["zh"]["material_page"]["caption"] = "面向“我已经有材料或配方，想先判断它属于什么材料体系、具有什么共性特征”的入口。"
TEXTS["en"]["material_page"]["title"] = "Material-System Analysis"
TEXTS["en"]["material_page"]["caption"] = "For users who already have a material or formulation and want to identify its material class and shared behavior first."


TEXTS["zh"]["home"]["cards"][0]["desc"] = "从目标需求库反推核心性能需求、候选材料方向和推荐文献检索式。"
TEXTS["zh"]["home"]["cards"][1]["desc"] = "从材料规则库判断这个体系的门类、共性特征、适配性和潜在不足。"
TEXTS["zh"]["home"]["cards"][2]["title"] = "我还没有流变数据，应该先做哪些低成本测试？"
TEXTS["zh"]["home"]["cards"][2]["desc"] = "先做针尖出丝、单道连续性和简单堆叠等低成本测试，做完后再进入打印实验分析。"
TEXTS["en"]["home"]["cards"][0]["desc"] = "Infer hidden requirements, candidate material directions, and recommended literature search strings from the target side."
TEXTS["en"]["home"]["cards"][1]["desc"] = "Use the material-rule library to identify the class, shared features, fit, and likely shortcomings of this system."
TEXTS["en"]["home"]["cards"][2]["title"] = "I do not have rheology yet. What low-cost tests should I run first?"
TEXTS["en"]["home"]["cards"][2]["desc"] = "Start with needle extrusion, single-line continuity, and simple stacking checks before entering printing experiment analysis."

TEXTS["zh"]["matrix_page"]["gate_tests_header"] = "还没有流变数据时，建议先做这些低成本测试"
TEXTS["zh"]["matrix_page"]["gate_tests_body_1"] = "建议优先做三类低成本打印前测试：针尖出丝是否连续、单道打印是否明显铺展，以及简单堆叠或层间保持是否稳定。这样可以先判断材料是否具备基础可挤出性和最初的沉积保持能力。"
TEXTS["zh"]["matrix_page"]["gate_tests_body_2"] = "做完这些测试后，你就可以继续在本页录入针尖出丝记录和单道打印标签，用这里的打印实验分析模块整理结果、判断窗口。"
TEXTS["en"]["matrix_page"]["gate_tests_header"] = "Low-cost tests to run before rheology"
TEXTS["en"]["matrix_page"]["gate_tests_body_1"] = "Start with three low-cost pre-rheology checks: whether needle extrusion is continuous, whether single-line deposition spreads too much, and whether simple stacking remains stable. These tests help judge baseline extrudability and early shape retention."
TEXTS["en"]["matrix_page"]["gate_tests_body_2"] = "After that, you can continue on this page by entering needle-extrusion records and single-line labels to organize the results and judge the printable window."

TEXTS["zh"]["home"]["cards"][5]["desc"] = "将本轮目标、材料、现象和建议沉淀为结构化案例；进入后可自动预填，便于后续检索复用。"
TEXTS["en"]["home"]["cards"][5]["desc"] = "Save the current target, material, observations, and recommendations as a structured case. The save form can be prefilled for later retrieval and reuse."

TEXTS["zh"]["home"]["cards"][5]["desc"] = "将本轮流变与打印实验结论沉淀为结构化案例；进入后可自动预填材料、现象与建议，并补充构成、配比和制备方法。"
TEXTS["en"]["home"]["cards"][5]["desc"] = "Save the current rheology and printing conclusions as a structured case. The form can prefill material, observations, and recommendations while letting you add composition, ratio, and preparation details."

TEXTS["zh"]["case_page"]["entry_hint"] = "你当前是从首页的“保存实验”入口进入的。系统会优先整理本轮流变分析和打印实验分析结果，并在下方表单中自动预填案例草稿。"
TEXTS["en"]["case_page"]["entry_hint"] = "You entered from the homepage save-case entry. The system will prioritize the current rheology and printing-analysis results and prefill a case draft below."
TEXTS["zh"]["case_page"]["prefill_hint"] = "已根据本轮流变与打印实验结果生成案例草稿；若之前未记录完整配方，请继续补充材料构成、配比和制备方法。"
TEXTS["en"]["case_page"]["prefill_hint"] = "A case draft has been generated from the current rheology and printing results. If the formulation was not fully recorded earlier, please add composition, ratio, and preparation details."
TEXTS["zh"]["case_page"]["case_name"] = "案例命名"
TEXTS["en"]["case_page"]["case_name"] = "Case name"
TEXTS["zh"]["case_page"]["material_components"] = "材料构成"
TEXTS["en"]["case_page"]["material_components"] = "Material components"
TEXTS["zh"]["case_page"]["material_ratio"] = "组分配比"
TEXTS["en"]["case_page"]["material_ratio"] = "Component ratio"
TEXTS["zh"]["case_page"]["preparation_method"] = "制备/合成方法"
TEXTS["en"]["case_page"]["preparation_method"] = "Preparation / synthesis method"
TEXTS["zh"]["case_page"]["detail_record"] = "详细实验记录"
TEXTS["en"]["case_page"]["detail_record"] = "Detailed experiment record"
TEXTS["zh"]["case_page"]["detail_header"] = "点击查看详细实验记录"
TEXTS["en"]["case_page"]["detail_header"] = "Click to view detailed experiment records"
TEXTS["zh"]["case_page"]["detail_expand"] = "详细记录"
TEXTS["en"]["case_page"]["detail_expand"] = "detailed record"


def t(lang: str, key: str) -> Any:
    current = TEXTS.get(lang, TEXTS["en"])
    value: Any = current
    for part in key.split("."):
        value = value[part]
    return value
