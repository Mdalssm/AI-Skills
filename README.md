# AI-Skills

通用 AI Agent 技能库，用于文档处理、翻译等可复用工作流。

## 技能目录

- [SDM 国际工程资料翻译（PDF / Word）](sdm-international-engineering-translation/SKILL.md) 适用于各语种的工程规范、技术规格书、法规、地勘报告等 PDF 和 Word 资料。保留已有英文对照，独立英文译成中文。默认交付中文 PDF，明确要求时可交付可编辑的 Word 文档或两种格式。详见[最新版翻译规则](https://github.com/Mdalssm/AI-Skills/blob/main/sdm-international-engineering-translation/SKILL.md)。

- [专题会议纪要生成](topic-meeting-minutes/SKILL.md)：具备授权项目资源和 DOCX 能力的 Agent 可直接按自然语言、截图或会议要点调用，使用正式 Word 母版生成英中对照纪要，或另存修订既有纪要。通常只交可编辑 Word；文号、人员、议题、PIC、Deadline、附件与双语一致性按该 Skill 核对。

## 使用方法

翻译资料时，导入完整的 `sdm-international-engineering-translation` 文件夹，或使用 `$sdm-international-engineering-translation` 调用已安装的技能。已使用旧版的项目请将链接和调用名称更新到[新入口](sdm-international-engineering-translation/SKILL.md)。各项目共用翻译流程，分别使用本项目的术语表和工作目录。

在支持 Agent Skills 的工具中导入相应技能文件夹，包括 `SKILL.md` 及其附属资源。请先检查目标工具的依赖与兼容性。各工具安装的副本需要在更新后重新同步。专题会议纪要支持 Agent 直接读取最新版 Skill 和授权私有项目资源后按自然语言执行，不要求用户重复上传已可访问的母版和名录或手填 JSON；项目私有入口由授权项目知识库提供，原件不得进入本公开仓库。

