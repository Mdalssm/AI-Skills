# AI-Skills

通用 AI Agent 技能库，用于文档处理、翻译等可复用工作流。

## 技能目录

- [越南工程规范翻译（2.0版本）](vietnamese-standard-translation/SKILL.md)：将越南语 TCVN、QCVN、法令等文件完整翻译成中文，保留技术数据、结构、图表与原版式。默认只交付中文 PDF，仅在用户明确要求交付 Word 时生成可编辑的 Word 文档。具体规则以[最新版 SKILL.md](https://github.com/Mdalssm/AI-Skills/blob/main/vietnamese-standard-translation/SKILL.md) 为准。

- [专题会议纪要生成](topic-meeting-minutes/SKILL.md)：具备授权项目资源和 DOCX 能力的 Agent 可直接按自然语言、截图或会议要点调用，使用正式 Word 母版生成英中对照纪要，或另存修订既有纪要。通常只交可编辑 Word；文号、人员、议题、PIC、Deadline、附件与双语一致性按该 Skill 核对。

## 使用方法

在支持 Agent Skills 的工具中导入相应技能文件夹，包括 `SKILL.md` 及其附属资源。请先检查目标工具的依赖与兼容性。各工具安装的副本需要在更新后重新同步。专题会议纪要支持 Agent 直接读取最新版 Skill 和授权私有项目资源后按自然语言执行，不要求用户重复上传已可访问的母版和名录或手填 JSON；项目私有入口由授权项目知识库提供，原件不得进入本公开仓库。

